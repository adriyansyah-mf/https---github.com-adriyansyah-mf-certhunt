# CertHunt - Fixes Applied

## Issue 1: Database Tables Not Created

**Problem**: `relation "certificates" does not exist`

**Root Cause**: Database tables were not being created automatically when services started.

**Solution Applied**:

1. Created `backend/init_db.py` - Python script to create all database tables
2. Created `backend/entrypoint.sh` - Shell script to:
   - Wait for PostgreSQL to be ready
   - Run init_db.py to create tables
   - Start the application
3. Updated `backend/Dockerfile` to use entrypoint
4. Updated `docker-compose.yml` to pass required environment variables
5. Added Alembic migrations for future schema changes

**Files Changed**:
- `backend/init_db.py` (new)
- `backend/entrypoint.sh` (new)
- `backend/Dockerfile` (updated)
- `docker-compose.yml` (updated)
- `backend/alembic/` (new directory with migrations)

**How to Apply**:
```bash
# Stop all services and remove volumes
docker-compose down -v

# Rebuild images
docker-compose build

# Start services
docker-compose up -d

# Check logs
docker-compose logs -f backend
```

**Expected Output**:
```
certhunt-backend  | Waiting for PostgreSQL to be ready...
certhunt-backend  | PostgreSQL is up - initializing database
certhunt-backend  | INFO:__main__:Creating database tables...
certhunt-backend  | INFO:__main__:Database tables created successfully!
certhunt-backend  | Starting application
```

**Verify Tables Created**:
```bash
docker-compose exec postgres psql -U certhunt -d certhunt -c "\dt"
```

Expected output:
```
             List of relations
 Schema |      Name       | Type  |  Owner
--------+-----------------+-------+---------
 public | certificates    | table | certhunt
 public | search_history  | table | certhunt
 public | users           | table | certhunt
```

---

## Issue 2: Frontend Build Error

**Problem**: Syntax error in JSX with Fragment (`<>`)

**Root Cause**: Next.js configuration had `output: 'standalone'` which is for production builds.

**Solution Applied**:

1. Updated `frontend/next.config.js` to use development-friendly config:
   - Removed `output: 'standalone'`
   - Added `reactStrictMode: true`
   - Added `swcMinify: true`

**Files Changed**:
- `frontend/next.config.js` (updated)

**How to Apply**:
```bash
# Rebuild frontend
docker-compose build frontend

# Restart frontend
docker-compose up -d frontend

# Check logs
docker-compose logs -f frontend
```

**Verify Frontend Running**:
```bash
# Check if frontend is accessible
curl http://localhost:3000

# Or open in browser
# http://localhost:3000
```

---

## Complete Fix Procedure

If you're starting fresh or having issues, follow this complete procedure:

### 1. Clean Everything
```bash
# Stop and remove all containers and volumes
docker-compose down -v

# Remove any dangling images (optional)
docker system prune -f
```

### 2. Rebuild All Images
```bash
# Rebuild all services
docker-compose build --no-cache
```

### 3. Start Services
```bash
# Start all services
docker-compose up -d
```

### 4. Monitor Startup
```bash
# Watch logs from all services
docker-compose logs -f

# Or watch specific services
docker-compose logs -f backend
docker-compose logs -f certstream-worker
docker-compose logs -f frontend
```

### 5. Verify Each Service

**PostgreSQL**:
```bash
docker-compose exec postgres pg_isready -U certhunt
# Should return: postgres:5432 - accepting connections
```

**Redis**:
```bash
docker-compose exec redis redis-cli ping
# Should return: PONG
```

**Elasticsearch**:
```bash
curl http://localhost:9200/_cluster/health
# Should return JSON with status: "green" or "yellow"
```

**Backend**:
```bash
curl http://localhost:8000/health
# Should return: {"status":"healthy","redis":true,"elasticsearch":true}
```

**Frontend**:
```bash
curl http://localhost:3000
# Should return HTML
```

### 6. Check Database Tables
```bash
docker-compose exec postgres psql -U certhunt -d certhunt -c "\dt"
# Should list: users, certificates, search_history
```

### 7. Watch CertStream Worker
```bash
docker-compose logs -f certstream-worker
```

Expected to see:
```
Starting CertStream listener...
Connecting to: wss://certstream.calidog.io/
New certificate: example.com (ID: 1)
Indexed in Elasticsearch: example.com
```

### 8. Test the Application

1. Open browser: http://localhost:3000
2. Click "Register"
3. Create account:
   - Email: test@example.com
   - Username: testuser
   - Password: password123
4. Navigate to "Search"
5. Try query: `wildcard:true`
6. Check if certificates appear

---

## Troubleshooting

### Issue: Port Already in Use

**Symptom**: Error binding to port

**Check**:
```bash
# Windows
netstat -ano | findstr "3000 8000 5432 6379 9200"

# Linux/Mac
lsof -i :3000 -i :8000 -i :5432 -i :6379 -i :9200
```

**Solution**: Stop the other service or change port in `docker-compose.yml`

---

### Issue: Out of Memory

**Symptom**: Services crashing, Docker slow

**Check**:
```bash
docker stats
```

**Solution**:
1. Increase Docker memory in Docker Desktop (Settings > Resources > Memory) to at least 4GB
2. Or reduce Elasticsearch heap in `docker-compose.yml`:
```yaml
elasticsearch:
  environment:
    - "ES_JAVA_OPTS=-Xms256m -Xmx256m"
```

---

### Issue: Backend Can't Connect to PostgreSQL

**Symptom**: Backend logs show connection refused

**Check**:
```bash
docker-compose ps postgres
docker-compose logs postgres
```

**Solution**:
1. Wait longer (PostgreSQL takes time to initialize)
2. Check if PostgreSQL is healthy:
   ```bash
   docker-compose exec postgres pg_isready -U certhunt
   ```
3. Restart backend:
   ```bash
   docker-compose restart backend
   ```

---

### Issue: CertStream Worker Keeps Crashing

**Symptom**: Worker container exits immediately

**Check**:
```bash
docker-compose logs certstream-worker
```

**Common Causes**:
1. Database not ready - wait for backend to fully start
2. Import errors - rebuild image
3. CertStream service down - check https://certstream.calidog.io/

**Solution**:
```bash
# Ensure backend is running
docker-compose ps backend

# Restart worker
docker-compose restart certstream-worker
```

---

### Issue: Frontend Shows Blank Page

**Symptom**: Frontend loads but shows nothing

**Check**:
1. Browser console for errors (F12)
2. Frontend logs:
   ```bash
   docker-compose logs frontend
   ```

**Solution**:
```bash
# Rebuild and restart frontend
docker-compose build frontend
docker-compose up -d frontend
```

---

### Issue: Search Returns No Results

**Symptom**: Search works but returns 0 results

**Possible Causes**:
1. No certificates indexed yet (wait a few minutes)
2. Elasticsearch not working
3. Query syntax error

**Check**:
```bash
# Check if certificates exist in database
docker-compose exec postgres psql -U certhunt -d certhunt -c "SELECT COUNT(*) FROM certificates;"

# Check Elasticsearch
curl http://localhost:9200/certificates/_count
```

**Solution**:
- Wait for CertStream to index certificates (2-5 minutes)
- Try simpler query: just search without operators
- Check worker is running:
  ```bash
  docker-compose ps certstream-worker
  docker-compose logs -f certstream-worker
  ```

---

## Health Check Commands

Quick commands to verify everything is working:

```bash
# Check all containers are running
docker-compose ps

# Quick health check of all services
curl http://localhost:8000/health
curl http://localhost:9200/_cluster/health
docker-compose exec redis redis-cli ping
docker-compose exec postgres pg_isready -U certhunt

# Check database has data
docker-compose exec postgres psql -U certhunt -d certhunt -c "SELECT COUNT(*) FROM certificates;"

# Check Elasticsearch has data
curl http://localhost:9200/certificates/_count
```

---

## Getting Help

If you're still having issues:

1. Check all logs:
   ```bash
   docker-compose logs > all_logs.txt
   ```

2. Check this documentation:
   - [STARTUP_GUIDE.md](STARTUP_GUIDE.md) - Step-by-step setup
   - [QUICK_REFERENCE.md](QUICK_REFERENCE.md) - Command reference
   - [README.md](README.md) - Main documentation

3. Common issues are documented in [STARTUP_GUIDE.md](STARTUP_GUIDE.md)

---

## Summary of All Fixes

✅ Database initialization script added
✅ Entrypoint script for proper startup sequence
✅ Alembic migrations structure created
✅ Docker Compose dependencies fixed
✅ Frontend Next.js config optimized
✅ Comprehensive documentation added

All services should now start correctly and work as expected! 🎉
