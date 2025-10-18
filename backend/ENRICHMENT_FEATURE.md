# Domain Enrichment Feature

## Overview

The Domain Enrichment service automatically enriches certificate data with additional information including:
- IP address resolution
- Reverse DNS lookups
- Domain metadata

**✨ All enrichment data is automatically indexed in Elasticsearch**, making it fully searchable through the search API!

## Architecture

### Background Worker
A background worker runs continuously (default: every 60 seconds) to process pending certificates and enrich them with additional data.

### Components

1. **DomainEnrichmentService** (`app/services/domain_enrichment.py`)
   - Resolves domain names to IP addresses
   - Performs reverse DNS lookups
   - Gathers domain information
   - Updates certificate records in PostgreSQL
   - Automatically indexes enrichment data in Elasticsearch

2. **API Endpoints** (`app/routers/enrichment.py`)
   - `POST /api/v1/enrichment/certificate/{id}` - Trigger enrichment for specific certificate
   - `POST /api/v1/enrichment/batch` - Trigger batch enrichment
   - `GET /api/v1/enrichment/status/{id}` - Get enrichment status
   - `GET /api/v1/enrichment/stats` - Get enrichment statistics

3. **Database Fields** (added to `Certificate` model)
   - `ip_address` - Resolved IP address (IPv4/IPv6)
   - `reverse_dns` - List of reverse DNS hostnames
   - `domain_info` - Additional domain metadata
   - `enrichment_status` - Status: pending, processing, completed, failed
   - `enriched_at` - Timestamp of enrichment completion

## Searching Enriched Data

The search API supports new operators for querying enrichment data:

### New Search Operators

- `ip:192.168.1.1` - Find certificates by exact IP address
- `ip:192.168.0.0/24` - Find certificates in IP range (CIDR notation)
- `reversedns:example.com` or `rdns:example.com` - Search reverse DNS records
- `enriched:true` - Only show enriched certificates
- `enriched:false` - Only show unenriched certificates

### Search Examples

```bash
# Find all certificates for a specific IP
curl "http://localhost:8000/api/v1/search?query=ip:93.184.216.34"

# Find certificates in an IP range
curl "http://localhost:8000/api/v1/search?query=ip:192.168.1.0/24"

# Find certificates with specific reverse DNS
curl "http://localhost:8000/api/v1/search?query=reversedns:cloudflare.com"

# Combine with other operators
curl "http://localhost:8000/api/v1/search?query=domain:example.com%20enriched:true"

# Find all enriched certificates with wildcard domains
curl "http://localhost:8000/api/v1/search?query=wildcard:true%20enriched:true"
```

## Usage

### Automatic Enrichment
The background worker automatically processes certificates with `enrichment_status='pending'`:
- Runs every 60 seconds (configurable)
- Processes 10 certificates per batch (configurable)
- Adds 0.5 second delay between each certificate to avoid overwhelming DNS servers

### Manual Enrichment

#### Trigger Single Certificate Enrichment
```bash
curl -X POST "http://localhost:8000/api/v1/enrichment/certificate/123" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

#### Trigger Batch Enrichment
```bash
curl -X POST "http://localhost:8000/api/v1/enrichment/batch?batch_size=20" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

#### Check Enrichment Status
```bash
curl "http://localhost:8000/api/v1/enrichment/status/123"
```

#### Get Enrichment Statistics
```bash
curl "http://localhost:8000/api/v1/enrichment/stats"
```

## Response Examples

### Enrichment Status Response
```json
{
  "certificate_id": 123,
  "domain": "example.com",
  "enrichment_status": "completed",
  "ip_address": "93.184.216.34",
  "reverse_dns": ["example.com"],
  "domain_info": {
    "domain": "example.com",
    "ip_address": "93.184.216.34",
    "has_ip": true,
    "queried_at": "2025-10-16T10:30:00"
  },
  "enriched_at": "2025-10-16T10:30:00"
}
```

### Enrichment Statistics Response
```json
{
  "total_certificates": 1000,
  "pending": 50,
  "processing": 5,
  "completed": 940,
  "failed": 5,
  "completion_rate": 94.0
}
```

## Configuration

### Worker Interval
Change the background worker interval in `app/main.py`:
```python
enrichment_task = asyncio.create_task(start_enrichment_worker(db, interval=120))  # 120 seconds
```

### Batch Size
Adjust batch size in the service call:
```python
await service.enrich_pending_certificates(batch_size=20)  # Process 20 at a time
```

### DNS Delay
Modify delay between DNS queries in `domain_enrichment.py`:
```python
await asyncio.sleep(1.0)  # 1 second delay
```

## Database Migration

Run the migration to add enrichment fields:
```bash
# If using Alembic
alembic upgrade head

# If using automatic migration (on startup)
# The tables will be updated automatically when the app starts
```

## Error Handling

The enrichment service handles various errors:
- DNS resolution failures (domain not found, timeout)
- Reverse DNS lookup failures
- Database connection issues

Failed enrichments are marked with `enrichment_status='failed'` and can be retried manually.

## Performance Considerations

1. **DNS Rate Limiting**: 0.5s delay between requests prevents overwhelming DNS servers
2. **Batch Processing**: Processes certificates in batches to manage load
3. **Async Operations**: Uses asyncio for non-blocking DNS operations
4. **Database Indexing**: IP addresses are indexed for fast lookups

## Security Notes

- Manual enrichment endpoints require authentication
- Status and stats endpoints support optional authentication
- No sensitive data is logged or exposed
- DNS queries use standard system resolvers

## Future Enhancements

Potential additions to the enrichment service:
- WHOIS data collection
- SSL/TLS certificate chain validation
- Geolocation data for IP addresses
- ASN (Autonomous System Number) lookup
- DNS record enumeration (A, AAAA, MX, TXT, etc.)
- Domain reputation scoring
- Subdomain discovery
