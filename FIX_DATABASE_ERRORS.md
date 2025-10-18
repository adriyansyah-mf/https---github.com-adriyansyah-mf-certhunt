# Fix Database Transaction Errors

## Problem

You're seeing errors like:
```
(psycopg2.errors.InFailedSqlTransaction) current transaction is aborted
```

This happens because the enrichment columns (`ip_address`, `reverse_dns`, etc.) don't exist in your PostgreSQL database yet, but the code is trying to query them.

## Solution - Run Database Migration

### Option 1: Automatic Migration (Recommended)

Simply restart the backend container - it will automatically add the missing columns:

```bash
docker compose restart backend
```

Watch the logs to see the migration happen:
```bash
docker compose logs backend -f
```

You should see:
```
✓ Added column: ip_address
✓ Added column: reverse_dns
✓ Added column: domain_info
✓ Added column: enrichment_status
✓ Added column: enriched_at
✓ Created index on ip_address
```

### Option 2: Manual Migration Script

Run the migration script:

```bash
# On Linux/Mac/WSL
bash ADD_ENRICHMENT_COLUMNS.sh

# Or manually:
docker exec -it certhunt-backend python init_db.py
docker compose restart backend
```

### Option 3: Rebuild Everything (Nuclear Option)

If the above doesn't work, rebuild and recreate:

```bash
# Stop everything
docker compose down

# Rebuild backend with new code
docker compose up --build -d

# This will recreate tables with all columns
```

## Verify Migration Worked

### 1. Check columns exist:
```bash
docker exec -it certhunt-db psql -U postgres -d certhunt -c "\d certificates"
```

You should see:
```
 ip_address              | character varying(45)       |           |          |
 reverse_dns             | json                        |           |          |
 domain_info             | json                        |           |          |
 enrichment_status       | character varying(50)       |           | 'pending'::character varying
 enriched_at             | timestamp with time zone    |           |          |
```

### 2. Check backend logs are clean:
```bash
docker compose logs backend -f | grep -i enrich
```

Should see:
```
INFO:app.main:Started domain enrichment background worker
INFO:app.services.domain_enrichment:Starting domain enrichment worker
```

No more transaction errors!

### 3. Test enrichment:
```bash
# Trigger manual enrichment
curl -X POST "http://localhost:8000/api/v1/enrichment/batch?batch_size=5" \
  -H "Authorization: Bearer YOUR_TOKEN"

# Check stats
curl "http://localhost:8000/api/v1/enrichment/stats"
```

## What Was Changed

### 1. Updated `init_db.py`
- Now checks if enrichment columns exist
- Automatically adds missing columns via ALTER TABLE
- Safe to run multiple times (idempotent)

### 2. Updated `entrypoint.sh` (already calls init_db.py)
- Runs on every container start
- Ensures database schema is up to date

## Why This Happened

When you added the enrichment feature, the code updated `models.py` to include new columns, but your existing database didn't have those columns. The migration adds them without losing data.

## Common Issues

### Issue: "column already exists"
**Solution:** This is fine - the script detects existing columns and skips them.

### Issue: Still getting transaction errors
**Solution:**
1. Restart the backend: `docker compose restart backend`
2. Check logs: `docker compose logs backend --tail 50`
3. The old transaction needs to be cleared

### Issue: Migration script not found
**Solution:**
```bash
cd certhunt
chmod +x ADD_ENRICHMENT_COLUMNS.sh
./ADD_ENRICHMENT_COLUMNS.sh
```

## After Migration

Once migration completes:

1. ✅ Transaction errors will stop
2. ✅ Background enrichment worker will start processing
3. ✅ New certificates will get `enrichment_status='pending'` automatically
4. ✅ Enrichment data will be saved to both PostgreSQL and Elasticsearch
5. ✅ Certificate detail page will show IP addresses and reverse DNS

## Monitoring Enrichment

```bash
# Watch enrichment happen in real-time
docker compose logs backend -f | grep -i "enriched certificate"

# Check how many have been enriched
docker exec -it certhunt-db psql -U postgres -d certhunt -c \
  "SELECT enrichment_status, COUNT(*) FROM certificates GROUP BY enrichment_status;"

# Expected output:
#  enrichment_status | count
# -------------------+-------
#  pending           |   500
#  completed         |   450
#  failed            |     3
```

## Quick Fix Commands

```bash
# 1. Add columns
docker exec -it certhunt-backend python init_db.py

# 2. Restart to clear errors
docker compose restart backend

# 3. Verify it worked
docker compose logs backend | tail -20 | grep -i "enrichment"

# 4. Check database
docker exec -it certhunt-db psql -U postgres -d certhunt -c \
  "SELECT COUNT(*) as enriched FROM certificates WHERE enrichment_status='completed';"
```

That's it! Your enrichment system should now work properly.
