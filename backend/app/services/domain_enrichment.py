"""
Domain Enrichment Service
Performs IP resolution, reverse DNS lookups, and domain information gathering
"""
import asyncio
import socket
import logging
from typing import Optional, List, Dict, Any
from datetime import datetime
from sqlalchemy.orm import Session
from sqlalchemy import and_

logger = logging.getLogger(__name__)


class DomainEnrichmentService:
    """Service to enrich certificate data with IP and domain information"""

    def __init__(self, db: Session, es_client=None):
        self.db = db
        self.es_client = es_client

    async def resolve_domain_to_ip(self, domain: str) -> Optional[str]:
        """Resolve domain to IP address (IPv4/IPv6)"""
        try:
            # Remove wildcard prefix if present
            if domain.startswith('*.'):
                domain = domain[2:]

            # Remove protocol if present
            if '://' in domain:
                domain = domain.split('://')[1]

            # Remove path if present
            domain = domain.split('/')[0]

            # Perform DNS lookup
            loop = asyncio.get_event_loop()
            ip_address = await loop.run_in_executor(
                None,
                socket.gethostbyname,
                domain
            )
            return ip_address
        except (socket.gaierror, socket.herror, Exception) as e:
            logger.warning(f"Failed to resolve {domain}: {str(e)}")
            return None

    async def reverse_dns_lookup(self, ip_address: str) -> List[str]:
        """Perform reverse DNS lookup on IP address"""
        try:
            loop = asyncio.get_event_loop()
            hostnames = await loop.run_in_executor(
                None,
                socket.gethostbyaddr,
                ip_address
            )
            # hostnames returns (hostname, aliaslist, ipaddrlist)
            result = [hostnames[0]] if hostnames[0] else []
            result.extend(hostnames[1] if hostnames[1] else [])
            return list(set(result))  # Remove duplicates
        except (socket.gaierror, socket.herror, Exception) as e:
            logger.warning(f"Failed reverse DNS for {ip_address}: {str(e)}")
            return []

    async def get_domain_info(self, domain: str, ip_address: Optional[str]) -> Dict[str, Any]:
        """Gather additional domain information"""
        info = {
            'domain': domain,
            'ip_address': ip_address,
            'has_ip': ip_address is not None,
            'queried_at': datetime.utcnow().isoformat()
        }

        # Add more domain info gathering here (WHOIS, DNS records, etc.)
        # For now, we'll keep it simple

        return info

    async def _update_elasticsearch(self, cert) -> bool:
        """Update Elasticsearch index with enrichment data"""
        try:
            cert_data = {
                'domain': cert.domain,
                'all_domains': cert.all_domains,
                'issuer': cert.issuer,
                'subject': cert.subject,
                'not_before': cert.not_before.isoformat() if cert.not_before else None,
                'not_after': cert.not_after.isoformat() if cert.not_after else None,
                'serial_number': cert.serial_number,
                'fingerprint': cert.fingerprint,
                'is_wildcard': cert.is_wildcard,
                'created_at': cert.created_at.isoformat() if cert.created_at else None,
                'ip_address': cert.ip_address,
                'reverse_dns': cert.reverse_dns,
                'enrichment_status': cert.enrichment_status,
                'enriched_at': cert.enriched_at.isoformat() if cert.enriched_at else None
            }

            await self.es_client.index_certificate(cert.id, cert_data)
            logger.debug(f"Updated Elasticsearch for certificate {cert.id}")
            return True
        except Exception as e:
            logger.error(f"Failed to update Elasticsearch: {str(e)}")
            return False

    async def enrich_certificate(self, cert_id: int) -> bool:
        """Enrich a single certificate with IP and domain information"""
        from app.models import Certificate

        try:
            # Get certificate
            cert = self.db.query(Certificate).filter(Certificate.id == cert_id).first()
            if not cert:
                logger.warning(f"Certificate {cert_id} not found")
                return False

            # Mark as processing
            cert.enrichment_status = 'processing'
            self.db.commit()

            # Resolve domain to IP
            ip_address = await self.resolve_domain_to_ip(cert.domain)

            # Perform reverse DNS if we got an IP
            reverse_dns = []
            if ip_address:
                reverse_dns = await self.reverse_dns_lookup(ip_address)

            # Get additional domain info
            domain_info = await self.get_domain_info(cert.domain, ip_address)

            # Update certificate with enrichment data
            cert.ip_address = ip_address
            cert.reverse_dns = reverse_dns if reverse_dns else None
            cert.domain_info = domain_info
            cert.enrichment_status = 'completed'
            cert.enriched_at = datetime.utcnow()

            self.db.commit()

            # Update Elasticsearch index with enrichment data
            if self.es_client:
                try:
                    await self._update_elasticsearch(cert)
                except Exception as e:
                    logger.warning(f"Failed to update Elasticsearch for cert {cert_id}: {str(e)}")

            logger.info(f"Successfully enriched certificate {cert_id} for domain {cert.domain}")
            return True

        except Exception as e:
            logger.error(f"Failed to enrich certificate {cert_id}: {str(e)}")
            # Mark as failed
            cert = self.db.query(Certificate).filter(Certificate.id == cert_id).first()
            if cert:
                cert.enrichment_status = 'failed'
                self.db.commit()
            return False

    async def enrich_pending_certificates(self, batch_size: int = 10) -> int:
        """Enrich pending certificates in batches"""
        from app.models import Certificate

        try:
            # Get pending certificates
            pending_certs = (
                self.db.query(Certificate)
                .filter(
                    and_(
                        Certificate.enrichment_status == 'pending',
                        Certificate.ip_address.is_(None)
                    )
                )
                .limit(batch_size)
                .all()
            )

            if not pending_certs:
                logger.debug("No pending certificates to enrich")
                return 0

            # Process each certificate
            enriched_count = 0
            for cert in pending_certs:
                success = await self.enrich_certificate(cert.id)
                if success:
                    enriched_count += 1

                # Small delay to avoid overwhelming DNS servers
                await asyncio.sleep(0.5)

            logger.info(f"Enriched {enriched_count}/{len(pending_certs)} certificates")
            return enriched_count

        except Exception as e:
            logger.error(f"Error in batch enrichment: {str(e)}")
            return 0


async def start_enrichment_worker(db: Session, es_client=None, interval: int = 60):
    """Background worker that continuously enriches certificates"""
    service = DomainEnrichmentService(db, es_client)

    logger.info("Starting domain enrichment worker")

    while True:
        try:
            enriched = await service.enrich_pending_certificates(batch_size=10)
            if enriched > 0:
                logger.info(f"Enrichment cycle completed: {enriched} certificates processed")

            # Wait before next cycle
            await asyncio.sleep(interval)

        except Exception as e:
            logger.error(f"Error in enrichment worker: {str(e)}")
            await asyncio.sleep(interval)
