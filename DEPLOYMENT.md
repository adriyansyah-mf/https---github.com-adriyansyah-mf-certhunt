# CertHunt Deployment Guide

## Prerequisites

- Docker and Docker Compose installed
- At least 4GB RAM available
- Ports 3000, 8000, 5432, 6379, 9200 available

## Quick Start

1. Clone the repository:
```bash
git clone <repo-url>
cd certhunt
```

2. Copy environment variables:
```bash
cp .env.example .env
```

3. Edit `.env` file and update the `SECRET_KEY`:
```bash
# Generate a secure secret key
openssl rand -hex 32
```

4. Start all services:
```bash
docker-compose up -d
```

5. Wait for services to be ready (this may take 1-2 minutes):
```bash
docker-compose logs -f
```

6. Access the application:
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Documentation: http://localhost:8000/docs

## Service Overview

### Backend (FastAPI)
- Port: 8000
- Health check: http://localhost:8000/health
- API docs: http://localhost:8000/docs

### Frontend (Next.js)
- Port: 3000
- Dark theme UI
- Real-time search interface

### PostgreSQL
- Port: 5432
- Database: certhunt
- Stores certificates and user data

### Redis
- Port: 6379
- Caching layer for search results
- Improves performance

### Elasticsearch
- Port: 9200
- Search engine for certificates
- Enables advanced dorking queries

### CertStream Worker
- Background service
- Listens to CertStream websocket
- Automatically indexes new certificates

## Useful Commands

### View logs
```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f backend
docker-compose logs -f certstream-worker
```

### Restart services
```bash
# All services
docker-compose restart

# Specific service
docker-compose restart backend
```

### Stop all services
```bash
docker-compose down
```

### Clean everything (including data)
```bash
docker-compose down -v
```

### Rebuild images
```bash
docker-compose build
docker-compose up -d
```

## Monitoring

### Check service health
```bash
# Backend health
curl http://localhost:8000/health

# Elasticsearch health
curl http://localhost:9200/_cluster/health

# Redis health
docker-compose exec redis redis-cli ping
```

### View database
```bash
docker-compose exec postgres psql -U certhunt -d certhunt
```

## Troubleshooting

### Services won't start
1. Check if ports are available:
```bash
netstat -tulpn | grep -E '3000|8000|5432|6379|9200'
```

2. Check Docker resources (need at least 4GB RAM)

3. View logs for errors:
```bash
docker-compose logs
```

### CertStream worker not receiving data
1. Check worker logs:
```bash
docker-compose logs -f certstream-worker
```

2. Verify Elasticsearch connection:
```bash
curl http://localhost:9200/_cat/indices
```

3. Restart worker:
```bash
docker-compose restart certstream-worker
```

### Frontend can't connect to backend
1. Check NEXT_PUBLIC_API_URL in .env
2. Verify backend is running:
```bash
curl http://localhost:8000/health
```

### Elasticsearch uses too much memory
Edit docker-compose.yml and reduce ES_JAVA_OPTS:
```yaml
- "ES_JAVA_OPTS=-Xms256m -Xmx256m"
```

## Production Deployment

For production deployment:

1. Update `.env` file:
   - Use strong SECRET_KEY
   - Set DEBUG=false
   - Update CORS_ORIGINS
   - Use production database credentials

2. Use production Docker Compose:
```bash
docker-compose -f docker-compose.prod.yml up -d
```

3. Set up reverse proxy (nginx/traefik) for SSL

4. Set up backups for PostgreSQL data

5. Monitor logs and set up alerts

6. Consider scaling:
   - Multiple backend instances
   - Redis cluster
   - Elasticsearch cluster

## Backup and Restore

### Backup database
```bash
docker-compose exec postgres pg_dump -U certhunt certhunt > backup.sql
```

### Restore database
```bash
cat backup.sql | docker-compose exec -T postgres psql -U certhunt -d certhunt
```

## Security Considerations

1. Change default passwords in production
2. Use environment-specific .env files
3. Enable Elasticsearch security in production
4. Set up firewall rules
5. Use HTTPS in production
6. Regularly update dependencies
7. Monitor for vulnerabilities

## Performance Tuning

1. Adjust PostgreSQL connection pool size
2. Configure Redis maxmemory policy
3. Tune Elasticsearch heap size
4. Enable Redis persistence for important data
5. Set up database indexes for frequently queried fields
6. Use CDN for frontend static assets

## Scaling

### Horizontal Scaling
- Run multiple backend instances behind load balancer
- Use Redis for session storage
- Set up Elasticsearch cluster
- Use managed PostgreSQL (RDS, etc.)

### Vertical Scaling
- Increase container resources in docker-compose.yml
- Allocate more memory to Elasticsearch
- Increase PostgreSQL shared_buffers
