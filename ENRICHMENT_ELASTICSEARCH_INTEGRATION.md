# Enrichment Data → Elasticsearch Integration

## Summary

Yes! **All enrichment data is now automatically saved to Elasticsearch** and is fully searchable.

## What Happens When a Certificate is Enriched

1. **Domain Resolution**: The service resolves the domain to an IP address
2. **Reverse DNS Lookup**: Gets hostnames from the IP
3. **Save to PostgreSQL**: Updates the Certificate record with enrichment data
4. **Index in Elasticsearch**: Automatically indexes all enrichment fields to Elasticsearch
5. **Searchable**: Data becomes immediately searchable via the search API

## Elasticsearch Fields Added

The following enrichment fields are now indexed in Elasticsearch:

```json
{
  "ip_address": "93.184.216.34",           // Type: ip (supports CIDR queries)
  "reverse_dns": ["example.com"],          // Type: keyword (array)
  "enrichment_status": "completed",        // Type: keyword
  "enriched_at": "2025-10-16T10:30:00"    // Type: date
}
```

## Search Capabilities

### IP Address Searches

```bash
# Exact IP match
GET /api/v1/search?query=ip:93.184.216.34

# CIDR range (find all certs in a subnet)
GET /api/v1/search?query=ip:192.168.1.0/24

# Find all AWS IPs in a range
GET /api/v1/search?query=ip:54.239.0.0/16
```

### Reverse DNS Searches

```bash
# Find all certificates with Cloudflare reverse DNS
GET /api/v1/search?query=reversedns:cloudflare.com

# Alternative syntax
GET /api/v1/search?query=rdns:amazonaws.com
```

### Enrichment Status Filters

```bash
# Only show enriched certificates
GET /api/v1/search?query=enriched:true

# Only show pending enrichment
GET /api/v1/search?query=enriched:false
```

### Combined Searches

```bash
# Wildcard domains on Cloudflare IPs
GET /api/v1/search?query=wildcard:true ip:104.16.0.0/16

# Let's Encrypt certs that have been enriched
GET /api/v1/search?query=issuer:LetsEncrypt enriched:true

# Domain with reverse DNS lookup
GET /api/v1/search?query=domain:example.com reversedns:cloudflare.com
```

## Architecture Flow

```
Certificate Created
       ↓
Background Worker Picks It Up (every 60s)
       ↓
DNS Resolution + Reverse Lookup
       ↓
Save to PostgreSQL ← ─────────┐
       ↓                       │
Update Elasticsearch ← ───────┘ (Both updated atomically)
       ↓
Now Searchable via API
```

## Key Benefits

1. **Fast Searches**: Elasticsearch's IP data type supports efficient CIDR queries
2. **Reverse DNS Discovery**: Find all domains hosted on the same infrastructure
3. **Infrastructure Mapping**: Map certificates to hosting providers
4. **Real-time**: Updates are indexed immediately after enrichment
5. **Combined Queries**: Mix IP/DNS searches with domain/issuer filters

## Example Use Cases

### Security Research
- Find all certificates on a suspicious IP range
- Track certificate deployment across an organization's IP space
- Identify shared hosting environments

### Infrastructure Mapping
- Discover all domains on Cloudflare
- Find AWS-hosted certificates
- Map CDN usage patterns

### Certificate Monitoring
- Track when certificates get new IPs (domain migrations)
- Monitor reverse DNS changes
- Alert on unexpected infrastructure changes

## Implementation Details

### Code Locations

- **Elasticsearch Mapping**: `app/elasticsearch_client.py` (lines 65-76)
- **Search Operators**: `app/elasticsearch_client.py` (lines 217-235)
- **Indexing Logic**: `app/services/domain_enrichment.py` (_update_elasticsearch method)
- **Worker Integration**: `app/main.py` (passes es_client to worker)

### Data Flow

```python
# When enrichment completes:
cert.ip_address = "93.184.216.34"
cert.reverse_dns = ["example.com"]
cert.enrichment_status = "completed"
db.commit()

# Immediately after:
await es_client.index_certificate(cert.id, {
    "ip_address": cert.ip_address,
    "reverse_dns": cert.reverse_dns,
    "enrichment_status": cert.enrichment_status,
    # ... all other certificate fields
})
```

## Performance Notes

- Elasticsearch's `ip` field type is optimized for IP range queries
- CIDR queries are fast even on large datasets
- Reverse DNS array searches use keyword type for exact matching
- All enrichment fields are indexed (no _source-only fields)

## Testing Enrichment Searches

1. **Check enrichment stats**:
   ```bash
   curl http://localhost:8000/api/v1/enrichment/stats
   ```

2. **Search enriched certificates**:
   ```bash
   curl "http://localhost:8000/api/v1/search?query=enriched:true"
   ```

3. **Find certificates by IP**:
   ```bash
   curl "http://localhost:8000/api/v1/search?query=ip:YOUR_IP"
   ```

4. **Check specific certificate**:
   ```bash
   curl http://localhost:8000/api/v1/certificates/123
   # Look for ip_address and reverse_dns fields
   ```

## Troubleshooting

If searches aren't returning enrichment data:

1. Check if Elasticsearch is connected:
   ```bash
   curl http://localhost:8000/health
   ```

2. Verify certificates are enriched:
   ```bash
   curl http://localhost:8000/api/v1/enrichment/stats
   ```

3. Check background worker logs:
   ```bash
   docker compose logs backend | grep -i enrich
   ```

4. Manually trigger enrichment:
   ```bash
   curl -X POST http://localhost:8000/api/v1/enrichment/batch \
     -H "Authorization: Bearer YOUR_TOKEN"
   ```
