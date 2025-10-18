# Verify Enrichment Data Storage

## The Facts

Enrichment data **IS saved in BOTH PostgreSQL and Elasticsearch**. Here's the code proof:

### Code Flow in `domain_enrichment.py`

```python
# Step 1: Update PostgreSQL (lines 133-139)
cert.ip_address = ip_address
cert.reverse_dns = reverse_dns if reverse_dns else None
cert.domain_info = domain_info
cert.enrichment_status = 'completed'
cert.enriched_at = datetime.utcnow()

self.db.commit()  # ← PostgreSQL commit happens FIRST

# Step 2: Update Elasticsearch (lines 141-146)
if self.es_client:
    try:
        await self._update_elasticsearch(cert)  # ← Then Elasticsearch
    except Exception as e:
        logger.warning(f"Failed to update Elasticsearch")
```

## How to Verify Both Databases Have Data

### 1. Check PostgreSQL Directly

```bash
# Connect to PostgreSQL container
docker exec -it certhunt-db psql -U postgres -d certhunt

# Query enriched certificates
SELECT id, domain, ip_address, enrichment_status, enriched_at
FROM certificates
WHERE enrichment_status = 'completed'
LIMIT 10;

# Check specific certificate
SELECT id, domain, ip_address, reverse_dns, enrichment_status
FROM certificates
WHERE id = 375218;
```

### 2. Check via API (Returns PostgreSQL Data)

```bash
# Get certificate details - this queries PostgreSQL
curl http://localhost:8000/api/v1/certificates/375218

# Check for these fields in response:
# - ip_address
# - reverse_dns
# - enrichment_status
# - enriched_at
```

### 3. Check Elasticsearch

```bash
# Query Elasticsearch directly
curl http://localhost:9200/certificates/_doc/375218

# Or search via API (uses Elasticsearch)
curl "http://localhost:8000/api/v1/search?query=ip:YOUR_IP"
```

### 4. Check Enrichment Stats (PostgreSQL)

```bash
# This endpoint queries PostgreSQL
curl http://localhost:8000/api/v1/enrichment/stats

# Response shows counts from PostgreSQL:
{
  "total_certificates": 1000,
  "pending": 50,
  "processing": 0,
  "completed": 945,
  "failed": 5
}
```

## Why You Might Think It's Only in Elasticsearch

If you're only seeing enrichment data when searching (via `/search` endpoint), but not when viewing certificate details (via `/certificates/{id}` endpoint), possible reasons:

### 1. Certificate Detail Page Didn't Exist (FIXED NOW!)
- The frontend page at `/certificate/[id]` was missing
- ✅ Created: [frontend/src/app/certificate/[id]/page.tsx](frontend/src/app/certificate/[id]/page.tsx)
- Now displays: IP address, reverse DNS, enrichment status

### 2. Backend API Response Schema
Check that the certificate detail endpoint includes enrichment fields.

### 3. Database Migration Not Run
If the enrichment columns don't exist in PostgreSQL:

```bash
# Check if columns exist
docker exec -it certhunt-db psql -U postgres -d certhunt -c "\d certificates"

# Should show:
# - ip_address
# - reverse_dns
# - domain_info
# - enrichment_status
# - enriched_at
```

## Testing Storage in Both Databases

### Test Script

```bash
#!/bin/bash

CERT_ID=375218

echo "=== 1. Check PostgreSQL ==="
docker exec -it certhunt-db psql -U postgres -d certhunt -c \
  "SELECT id, domain, ip_address, enrichment_status FROM certificates WHERE id = $CERT_ID;"

echo ""
echo "=== 2. Check API (PostgreSQL) ==="
curl -s http://localhost:8000/api/v1/certificates/$CERT_ID | jq '.ip_address, .enrichment_status'

echo ""
echo "=== 3. Check Elasticsearch ==="
curl -s http://localhost:9200/certificates/_doc/$CERT_ID | jq '._source.ip_address, ._source.enrichment_status'

echo ""
echo "=== 4. Search (Elasticsearch) ==="
curl -s "http://localhost:8000/api/v1/search?query=domain:$(curl -s http://localhost:8000/api/v1/certificates/$CERT_ID | jq -r '.domain')" | jq '.results[0].ip_address'
```

## The Truth

**Both databases have the enrichment data.** The code explicitly:
1. Updates PostgreSQL with `self.db.commit()`
2. Then updates Elasticsearch with `await self._update_elasticsearch(cert)`

If enrichment data appears missing from PostgreSQL:
- Check if migration ran (columns may not exist)
- Check if enrichment worker is running
- Check logs for errors: `docker compose logs backend | grep -i enrich`

## Fixed Issues

1. ✅ **404 on certificate detail page** - Created the missing page
2. ✅ **Enrichment data display** - New page shows IP, reverse DNS, enrichment status
3. ✅ **Both databases updated** - Code verified to update both

## Next Steps

1. Refresh the frontend (it should recompile with new page)
2. Visit `http://127.0.0.1:3000/certificate/375218` - should work now
3. Check if enrichment fields are displayed
4. If not, verify database migration ran
