from elasticsearch import AsyncElasticsearch
from typing import Optional, Dict, List, Any
from app.config import get_settings
import logging

settings = get_settings()
logger = logging.getLogger(__name__)


class ElasticsearchClient:
    def __init__(self):
        self.client: Optional[AsyncElasticsearch] = None
        self.index_name = settings.ELASTICSEARCH_INDEX

    async def connect(self):
        """Connect to Elasticsearch"""
        self.client = AsyncElasticsearch([settings.ELASTICSEARCH_URL])
        await self.create_index()

    async def disconnect(self):
        """Disconnect from Elasticsearch"""
        if self.client:
            await self.client.close()

    async def create_index(self):
        """Create index with mappings if it doesn't exist"""
        if not self.client:
            return

        index_exists = await self.client.indices.exists(index=self.index_name)
        if not index_exists:
            mapping = {
                "mappings": {
                    "properties": {
                        "domain": {
                            "type": "keyword"
                        },
                        "all_domains": {
                            "type": "keyword"
                        },
                        "issuer": {
                            "type": "keyword"
                        },
                        "subject": {
                            "type": "text"
                        },
                        "not_before": {
                            "type": "date"
                        },
                        "not_after": {
                            "type": "date"
                        },
                        "serial_number": {
                            "type": "keyword"
                        },
                        "fingerprint": {
                            "type": "keyword"
                        },
                        "is_wildcard": {
                            "type": "boolean"
                        },
                        "created_at": {
                            "type": "date"
                        },
                        "ip_address": {
                            "type": "ip"
                        },
                        "reverse_dns": {
                            "type": "keyword"
                        },
                        "enrichment_status": {
                            "type": "keyword"
                        },
                        "enriched_at": {
                            "type": "date"
                        }
                    }
                }
            }
            await self.client.indices.create(index=self.index_name, body=mapping)
            logger.info(f"Created Elasticsearch index: {self.index_name}")

    async def index_certificate(self, cert_id: int, cert_data: Dict[str, Any]) -> bool:
        """Index a certificate document"""
        if not self.client:
            return False

        try:
            await self.client.index(
                index=self.index_name,
                id=cert_id,
                document=cert_data
            )
            return True
        except Exception as e:
            logger.error(f"Error indexing certificate {cert_id}: {e}")
            return False

    async def search_certificates(
        self,
        query: str,
        page: int = 1,
        page_size: int = 20,
        sort_by: str = "created_at",
        sort_order: str = "desc"
    ) -> Dict[str, Any]:
        """
        Search certificates with advanced query parsing
        Supports operators like:
        - domain:example.com
        - issuer:"Let's Encrypt"
        - wildcard:true
        - date:2024-01-01..2024-12-31
        - ip:192.168.1.1
        - ip:192.168.0.0/24 (CIDR notation)
        - reversedns:example.com
        """
        if not self.client:
            return {"total": 0, "hits": []}

        # Parse query and build Elasticsearch query
        es_query = self._build_query(query)

        # Calculate offset
        offset = (page - 1) * page_size

        try:
            response = await self.client.search(
                index=self.index_name,
                body={
                    "query": es_query,
                    "from": offset,
                    "size": page_size,
                    "sort": [{sort_by: {"order": sort_order}}]
                }
            )

            hits = []
            for hit in response["hits"]["hits"]:
                hits.append({
                    "id": hit["_id"],
                    "score": hit["_score"],
                    **hit["_source"]
                })

            return {
                "total": response["hits"]["total"]["value"],
                "hits": hits
            }
        except Exception as e:
            logger.error(f"Error searching certificates: {e}")
            return {"total": 0, "hits": []}

    def _build_query(self, query: str) -> Dict[str, Any]:
        """
        Build Elasticsearch query from search string
        Supports dorking operators:
        - domain:example.com
        - subdomain:*.example.com or subdomain:example.com
        - issuer:"Let's Encrypt"
        - wildcard:true/false
        - date:2024-01-01..2024-12-31
        - ip:192.168.1.1 or ip:192.168.0.0/24 (CIDR)
        - reversedns:example.com
        """
        must_clauses = []
        filter_clauses = []

        # Split query into tokens
        import re
        tokens = re.findall(r'(\w+):("[^"]+"|[\S]+)|(\S+)', query)

        for token in tokens:
            if token[0]:  # Operator:value format
                operator = token[0]
                value = token[1].strip('"')

                if operator == "domain":
                    must_clauses.append({"term": {"domain": value}})

                elif operator == "subdomain":
                    # Search in all_domains array
                    if value.startswith("*."):
                        # Wildcard subdomain search
                        domain = value[2:]
                        must_clauses.append({
                            "wildcard": {"all_domains": f"*.{domain}"}
                        })
                    else:
                        must_clauses.append({
                            "wildcard": {"all_domains": f"*.{value}"}
                        })

                elif operator == "issuer":
                    must_clauses.append({"match_phrase": {"issuer": value}})

                elif operator == "wildcard":
                    is_wildcard = value.lower() == "true"
                    filter_clauses.append({"term": {"is_wildcard": is_wildcard}})

                elif operator == "date":
                    # Date range: 2024-01-01..2024-12-31
                    if ".." in value:
                        start, end = value.split("..")
                        filter_clauses.append({
                            "range": {
                                "created_at": {
                                    "gte": start,
                                    "lte": end
                                }
                            }
                        })

                elif operator == "org" or operator == "organization":
                    must_clauses.append({"match_phrase": {"subject": value}})

                elif operator == "ip":
                    # IP address search (supports CIDR notation)
                    filter_clauses.append({"term": {"ip_address": value}})

                elif operator == "reversedns" or operator == "rdns":
                    # Reverse DNS search
                    must_clauses.append({"term": {"reverse_dns": value}})

                elif operator == "enriched":
                    # Filter by enrichment status
                    is_enriched = value.lower() == "true"
                    if is_enriched:
                        filter_clauses.append({"term": {"enrichment_status": "completed"}})
                    else:
                        filter_clauses.append({
                            "bool": {
                                "must_not": {"term": {"enrichment_status": "completed"}}
                            }
                        })

            elif token[2]:  # Free text search
                text = token[2]
                must_clauses.append({
                    "multi_match": {
                        "query": text,
                        "fields": ["domain", "all_domains", "issuer", "subject", "reverse_dns"]
                    }
                })

        # If no specific queries, do a match_all
        if not must_clauses and not filter_clauses:
            return {"match_all": {}}

        # Build bool query
        bool_query = {"bool": {}}
        if must_clauses:
            bool_query["bool"]["must"] = must_clauses
        if filter_clauses:
            bool_query["bool"]["filter"] = filter_clauses

        return bool_query


# Global Elasticsearch client instance
es_client = ElasticsearchClient()


async def get_elasticsearch() -> ElasticsearchClient:
    """Dependency to get Elasticsearch client"""
    return es_client
