# CertHunt - Quick Reference Card

## Quick Start Commands

```bash
# Start all services
docker-compose up -d

# Stop all services
docker-compose down

# View logs
docker-compose logs -f

# Restart services
docker-compose restart

# Clean everything
docker-compose down -v
```

## Service URLs

| Service | URL |
|---------|-----|
| Frontend | http://localhost:3000 |
| Backend API | http://localhost:8000 |
| API Docs | http://localhost:8000/docs |
| PostgreSQL | localhost:5432 |
| Redis | localhost:6379 |
| Elasticsearch | http://localhost:9200 |

## Default Credentials

```
Database:
  User: certhunt
  Password: certhunt123
  Database: certhunt
```

## Search Operators

| Operator | Example | Description |
|----------|---------|-------------|
| `domain:` | `domain:example.com` | Exact domain match |
| `subdomain:` | `subdomain:*.example.com` | Subdomain search |
| `issuer:` | `issuer:"Let's Encrypt"` | Certificate issuer |
| `wildcard:` | `wildcard:true` | Wildcard certificates only |
| `date:` | `date:2024-01-01..2024-12-31` | Date range |
| `org:` | `org:"CloudFlare"` | Organization name |

## API Endpoints

### Authentication
```bash
# Register
POST /api/v1/auth/register
Body: {"email": "...", "username": "...", "password": "..."}

# Login
POST /api/v1/auth/login/json
Body: {"email": "...", "password": "..."}

# Get current user
GET /api/v1/auth/me
Header: Authorization: Bearer <token>
```

### Search
```bash
# Search certificates
POST /api/v1/search
Body: {"query": "domain:example.com", "page": 1, "page_size": 20}

# Get search history
GET /api/v1/search/history?limit=20
```

### Certificates
```bash
# Get latest certificates
GET /api/v1/certificates/latest?limit=50

# Get certificate by ID
GET /api/v1/certificates/{id}

# Get statistics
GET /api/v1/certificates/stats
```

## Docker Commands

### View Logs
```bash
docker-compose logs -f backend          # Backend logs
docker-compose logs -f frontend         # Frontend logs
docker-compose logs -f certstream-worker # Worker logs
docker-compose logs -f postgres         # PostgreSQL logs
docker-compose logs -f redis            # Redis logs
docker-compose logs -f elasticsearch    # Elasticsearch logs
```

### Restart Services
```bash
docker-compose restart backend
docker-compose restart certstream-worker
docker-compose restart frontend
```

### Execute Commands
```bash
# PostgreSQL shell
docker-compose exec postgres psql -U certhunt -d certhunt

# Redis CLI
docker-compose exec redis redis-cli

# Backend shell
docker-compose exec backend bash
```

## Database Commands

### PostgreSQL
```sql
-- Connect
\c certhunt

-- List tables
\dt

-- View certificates
SELECT * FROM certificates LIMIT 10;

-- Count certificates
SELECT COUNT(*) FROM certificates;

-- View users
SELECT id, email, username, created_at FROM users;

-- Search by domain
SELECT * FROM certificates WHERE domain LIKE '%example.com%';
```

### Redis
```bash
# Check connection
PING

# List all keys
KEYS *

# Get cache entry
GET search:domain:example.com:1:20:created_at:desc

# Clear all cache
FLUSHALL

# Monitor commands
MONITOR
```

### Elasticsearch
```bash
# Check health
curl http://localhost:9200/_cluster/health

# List indices
curl http://localhost:9200/_cat/indices?v

# View mappings
curl http://localhost:9200/certificates/_mapping

# Search
curl -X POST http://localhost:9200/certificates/_search \
  -H "Content-Type: application/json" \
  -d '{"query":{"match_all":{}}}'

# Count documents
curl http://localhost:9200/certificates/_count
```

## Troubleshooting

### Services Won't Start
```bash
# Check Docker status
docker ps -a

# Check logs for errors
docker-compose logs

# Restart Docker daemon
# Linux: sudo systemctl restart docker
# Windows: Restart Docker Desktop
```

### Port Already in Use
```bash
# Find process using port
# Linux/Mac: lsof -i :3000
# Windows: netstat -ano | findstr :3000

# Kill process
# Linux/Mac: kill -9 <PID>
# Windows: taskkill /PID <PID> /F
```

### Database Connection Issues
```bash
# Check PostgreSQL is running
docker-compose ps postgres

# Check connection
docker-compose exec postgres pg_isready -U certhunt

# Restart database
docker-compose restart postgres
```

### Elasticsearch Not Working
```bash
# Check health
curl http://localhost:9200/_cluster/health

# Check logs
docker-compose logs elasticsearch

# Increase memory (docker-compose.yml)
ES_JAVA_OPTS=-Xms512m -Xmx512m
```

### Worker Not Receiving Data
```bash
# Check worker logs
docker-compose logs -f certstream-worker

# Check if certificates are being created
SELECT COUNT(*) FROM certificates;

# Restart worker
docker-compose restart certstream-worker
```

## Performance Tips

### Optimize Search
- Use specific operators (domain:, issuer:) instead of free text
- Add date ranges to limit results
- Use pagination for large result sets

### Cache Settings
- Reduce TTL for frequently changing data
- Increase TTL for static data
- Monitor cache hit rate

### Database
- Add indexes for frequently queried fields
- Use EXPLAIN to analyze slow queries
- Regular VACUUM for PostgreSQL

## Environment Variables

```bash
# Backend
DATABASE_URL=postgresql://user:pass@host:5432/db
REDIS_URL=redis://host:6379/0
ELASTICSEARCH_URL=http://host:9200
SECRET_KEY=<generate with: openssl rand -hex 32>

# Frontend
NEXT_PUBLIC_API_URL=http://localhost:8000
```

## File Locations

```
Config files:
  .env                      - Environment variables
  docker-compose.yml        - Development compose
  docker-compose.prod.yml   - Production compose

Backend:
  backend/app/main.py       - FastAPI application
  backend/requirements.txt  - Python dependencies

Frontend:
  frontend/src/app/         - Next.js pages
  frontend/package.json     - Node dependencies

Docs:
  README.md                 - Main documentation
  API_DOCUMENTATION.md      - API reference
  DEPLOYMENT.md             - Deployment guide
```

## Useful URLs

- CertStream: https://certstream.calidog.io/
- FastAPI Docs: https://fastapi.tiangolo.com/
- Next.js Docs: https://nextjs.org/docs
- Elasticsearch Guide: https://www.elastic.co/guide/
- Docker Docs: https://docs.docker.com/

## Common Issues & Solutions

| Issue | Solution |
|-------|----------|
| Port 3000 in use | Change in docker-compose.yml or stop other service |
| Out of memory | Reduce Elasticsearch heap size |
| Slow search | Check Elasticsearch health, add indexes |
| Worker crashes | Check CertStream status, restart worker |
| Login fails | Check SECRET_KEY, verify database |

## Health Checks

```bash
# Backend
curl http://localhost:8000/health

# PostgreSQL
docker-compose exec postgres pg_isready

# Redis
docker-compose exec redis redis-cli ping

# Elasticsearch
curl http://localhost:9200/_cluster/health
```

## Backup & Restore

### Database Backup
```bash
docker-compose exec postgres pg_dump -U certhunt certhunt > backup.sql
```

### Database Restore
```bash
cat backup.sql | docker-compose exec -T postgres psql -U certhunt -d certhunt
```

## Security Checklist

- [ ] Change default passwords
- [ ] Update SECRET_KEY
- [ ] Enable HTTPS in production
- [ ] Configure firewall
- [ ] Regular security updates
- [ ] Monitor logs
- [ ] Implement rate limiting

---

For more details, see README.md and API_DOCUMENTATION.md
