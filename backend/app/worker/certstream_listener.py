import asyncio
import certstream
import logging
from datetime import datetime
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from elasticsearch import Elasticsearch
from app.config import get_settings
from app.models import Certificate

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

settings = get_settings()

# Database setup
engine = create_engine(settings.DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Elasticsearch setup
es = Elasticsearch([settings.ELASTICSEARCH_URL])


def process_certificate(message, context):
    """Process certificate from CertStream"""
    message_type = message.get("message_type")

    if message_type != "certificate_update":
        return

    data = message.get("data", {})
    leaf_cert = data.get("leaf_cert", {})
    all_domains = leaf_cert.get("all_domains", [])

    if not all_domains:
        return

    # Extract certificate information
    subject = leaf_cert.get("subject", {})
    issuer = leaf_cert.get("issuer", {})
    extensions = leaf_cert.get("extensions", {})

    # Determine if wildcard
    is_wildcard = any(domain.startswith("*.") for domain in all_domains)

    # Primary domain (first one)
    domain = all_domains[0]

    # Parse dates
    not_before = None
    not_after = None
    try:
        if "not_before" in leaf_cert:
            not_before = datetime.fromtimestamp(leaf_cert["not_before"])
        if "not_after" in leaf_cert:
            not_after = datetime.fromtimestamp(leaf_cert["not_after"])
    except:
        pass

    # Get issuer name
    issuer_name = issuer.get("O") or issuer.get("CN") or "Unknown"

    # Fingerprint
    fingerprint = leaf_cert.get("fingerprint", "")

    # Serial number
    serial_number = leaf_cert.get("serial_number", "")

    # Certificate index
    cert_index = data.get("cert_index")

    # Create certificate object
    certificate = Certificate(
        domain=domain,
        all_domains=all_domains,
        issuer=issuer_name,
        subject=subject.get("CN", ""),
        not_before=not_before,
        not_after=not_after,
        serial_number=serial_number,
        fingerprint=fingerprint,
        is_wildcard=is_wildcard,
        cert_index=str(cert_index) if cert_index else None,
        raw_data=message
    )

    # Save to database
    db = SessionLocal()
    try:
        # Check if certificate already exists (by fingerprint)
        existing = db.query(Certificate).filter(
            Certificate.fingerprint == fingerprint
        ).first()

        if existing:
            logger.debug(f"Certificate already exists: {domain}")
            return

        db.add(certificate)
        db.commit()
        db.refresh(certificate)

        logger.info(f"New certificate: {domain} (ID: {certificate.id})")

        # Index in Elasticsearch
        try:
            es_doc = {
                "domain": certificate.domain,
                "all_domains": certificate.all_domains,
                "issuer": certificate.issuer,
                "subject": certificate.subject,
                "not_before": certificate.not_before.isoformat() if certificate.not_before else None,
                "not_after": certificate.not_after.isoformat() if certificate.not_after else None,
                "serial_number": certificate.serial_number,
                "fingerprint": certificate.fingerprint,
                "is_wildcard": certificate.is_wildcard,
                "created_at": certificate.created_at.isoformat()
            }

            es.index(
                index=settings.ELASTICSEARCH_INDEX,
                id=certificate.id,
                document=es_doc
            )
            logger.debug(f"Indexed in Elasticsearch: {domain}")

        except Exception as e:
            logger.error(f"Error indexing certificate in Elasticsearch: {e}")

    except Exception as e:
        logger.error(f"Error saving certificate: {e}")
        db.rollback()
    finally:
        db.close()


def main():
    """Main function to start CertStream listener"""
    logger.info("Starting CertStream listener...")
    logger.info(f"Connecting to: {settings.CERTSTREAM_URL}")

    # Ensure Elasticsearch index exists
    try:
        if not es.indices.exists(index=settings.ELASTICSEARCH_INDEX):
            mapping = {
                "mappings": {
                    "properties": {
                        "domain": {"type": "keyword"},
                        "all_domains": {"type": "keyword"},
                        "issuer": {"type": "keyword"},
                        "subject": {"type": "text"},
                        "not_before": {"type": "date"},
                        "not_after": {"type": "date"},
                        "serial_number": {"type": "keyword"},
                        "fingerprint": {"type": "keyword"},
                        "is_wildcard": {"type": "boolean"},
                        "created_at": {"type": "date"}
                    }
                }
            }
            es.indices.create(index=settings.ELASTICSEARCH_INDEX, body=mapping)
            logger.info(f"Created Elasticsearch index: {settings.ELASTICSEARCH_INDEX}")
    except Exception as e:
        logger.error(f"Error creating Elasticsearch index: {e}")

    # Start listening
    try:
        certstream.listen_for_events(
            process_certificate,
            url=settings.CERTSTREAM_URL
        )
    except KeyboardInterrupt:
        logger.info("Shutting down CertStream listener...")
    except Exception as e:
        logger.error(f"Error in CertStream listener: {e}")
        raise


if __name__ == "__main__":
    main()
