# CertHunt - Startup Guide

## Langkah-langkah untuk Menjalankan CertHunt

### 1. Persiapan Awal

#### a. Pastikan Docker Terinstall
```bash
# Cek versi Docker
docker --version
docker-compose --version
```

Jika belum terinstall:
- **Windows**: Download [Docker Desktop](https://www.docker.com/products/docker-desktop)
- **Linux**: `sudo apt-get install docker.io docker-compose`
- **Mac**: Download [Docker Desktop](https://www.docker.com/products/docker-desktop)

#### b. Clone atau Navigasi ke Project Directory
```bash
cd c:\Users\wonka\Documents\certhunt
```

### 2. Konfigurasi Environment

```bash
# Copy file .env.example ke .env
cp .env.example .env

# Windows PowerShell
copy .env.example .env
```

File `.env` sudah dikonfigurasi dengan nilai default yang bisa langsung digunakan untuk development.

### 3. Build dan Start Services

#### Opsi A: Menggunakan Script (Termudah)

**Windows:**
```bash
start.bat
```

**Linux/Mac:**
```bash
chmod +x start.sh
./start.sh
```

#### Opsi B: Manual dengan Docker Compose

```bash
# Build images (pertama kali)
docker-compose build

# Start semua services
docker-compose up -d

# View logs
docker-compose logs -f
```

### 4. Tunggu Services Ready

Services membutuhkan waktu 1-2 menit untuk fully started. Anda bisa monitor dengan:

```bash
# View all logs
docker-compose logs -f

# View specific service
docker-compose logs -f backend
docker-compose logs -f certstream-worker
```

Tunggu hingga melihat:
- `PostgreSQL is up - initializing database`
- `Database tables created successfully!`
- `Starting application`
- `Application startup complete`
- `Starting CertStream listener...`

### 5. Verify Services Running

```bash
# Check status semua container
docker-compose ps

# Test backend health
curl http://localhost:8000/health

# Test frontend
curl http://localhost:3000
```

Expected output dari health check:
```json
{
  "status": "healthy",
  "redis": true,
  "elasticsearch": true
}
```

### 6. Access Aplikasi

- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs
- **API Redoc**: http://localhost:8000/redoc

### 7. Register User dan Mulai Searching

1. Buka http://localhost:3000
2. Klik "Register" atau navigate ke http://localhost:3000/register
3. Isi form:
   - Email: `user@example.com`
   - Username: `testuser`
   - Password: `password123` (min 8 characters)
4. Setelah register, otomatis login
5. Navigate ke "Search" atau http://localhost:3000/search
6. Coba search query, contoh:
   - `domain:example.com`
   - `issuer:"Let's Encrypt"`
   - `wildcard:true`

### 8. Monitor CertStream Worker

Worker akan mulai menerima certificates dari CertStream dalam beberapa detik:

```bash
# Monitor worker logs
docker-compose logs -f certstream-worker

# Should see:
# Starting CertStream listener...
# Connecting to: wss://certstream.calidog.io/
# New certificate: example.com (ID: 1)
# Indexed in Elasticsearch: example.com
```

### 9. Verify Data Masuk

#### Check Database
```bash
# Connect to PostgreSQL
docker-compose exec postgres psql -U certhunt -d certhunt

# Count certificates
SELECT COUNT(*) FROM certificates;

# View latest certificates
SELECT id, domain, issuer, created_at FROM certificates ORDER BY created_at DESC LIMIT 10;

# Exit
\q
```

#### Check Elasticsearch
```bash
# Get index info
curl http://localhost:9200/certificates

# Count documents
curl http://localhost:9200/certificates/_count

# Search test
curl -X POST http://localhost:9200/certificates/_search \
  -H "Content-Type: application/json" \
  -d '{"query":{"match_all":{}},"size":5}'
```

#### Check Redis Cache
```bash
# Connect to Redis
docker-compose exec redis redis-cli

# Check keys
KEYS *

# Exit
exit
```

### 10. Troubleshooting

#### Services Won't Start

**Problem**: Port already in use
```bash
# Check which ports are used
# Windows
netstat -ano | findstr "3000 8000 5432 6379 9200"

# Linux/Mac
lsof -i :3000 -i :8000 -i :5432 -i :6379 -i :9200
```

**Solution**: Stop the other service or change port in docker-compose.yml

---

**Problem**: Out of memory
```bash
# Check Docker resources
docker stats
```

**Solution**:
- Close other applications
- Increase Docker memory in Docker Desktop settings (min 4GB)
- Reduce Elasticsearch heap size in docker-compose.yml:
  ```yaml
  - "ES_JAVA_OPTS=-Xms256m -Xmx256m"
  ```

---

**Problem**: Database tables not created
```bash
# Check backend logs
docker-compose logs backend

# Manually init database
docker-compose exec backend python init_db.py
```

---

**Problem**: CertStream worker crashing
```bash
# Check logs
docker-compose logs certstream-worker

# Common issues:
# 1. Database not ready - wait a bit longer
# 2. Network issue - check internet connection
# 3. CertStream service down - check https://certstream.calidog.io/

# Restart worker
docker-compose restart certstream-worker
```

#### Frontend Issues

**Problem**: Can't connect to backend
- Check NEXT_PUBLIC_API_URL in .env
- Verify backend is running: `curl http://localhost:8000/health`
- Check browser console for errors

**Problem**: Build errors
```bash
# Rebuild frontend
docker-compose build frontend
docker-compose up -d frontend
```

#### Backend Issues

**Problem**: Import errors
```bash
# Rebuild backend
docker-compose build backend
docker-compose up -d backend
```

**Problem**: Database connection failed
```bash
# Check PostgreSQL is running
docker-compose ps postgres

# Check connection
docker-compose exec postgres pg_isready -U certhunt

# Restart database
docker-compose restart postgres
```

### 11. Stop Services

```bash
# Stop all services
docker-compose down

# Stop and remove volumes (delete all data)
docker-compose down -v

# Stop specific service
docker-compose stop backend
```

### 12. Restart Services

```bash
# Restart all
docker-compose restart

# Restart specific service
docker-compose restart backend
docker-compose restart certstream-worker
```

### 13. View Logs

```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f backend
docker-compose logs -f certstream-worker
docker-compose logs -f postgres

# Last 100 lines
docker-compose logs --tail=100 backend
```

### 14. Clean Up

```bash
# Stop and remove containers
docker-compose down

# Remove volumes (deletes data!)
docker-compose down -v

# Remove images
docker rmi certhunt-backend certhunt-frontend

# Full cleanup
docker-compose down -v
docker system prune -f
```

## Development Workflow

### Backend Development

```bash
# Run backend locally (without Docker)
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt

# Set environment variables
export DATABASE_URL=postgresql://certhunt:certhunt123@localhost:5432/certhunt
export REDIS_URL=redis://localhost:6379/0
export ELASTICSEARCH_URL=http://localhost:9200

# Initialize database
python init_db.py

# Run server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Frontend Development

```bash
# Run frontend locally
cd frontend
npm install

# Set environment
export NEXT_PUBLIC_API_URL=http://localhost:8000

# Run dev server
npm run dev
```

### Database Migrations

```bash
# Create new migration
cd backend
alembic revision --autogenerate -m "Description"

# Apply migrations
alembic upgrade head

# Rollback
alembic downgrade -1
```

## Production Deployment

See [DEPLOYMENT.md](DEPLOYMENT.md) for production deployment instructions.

## Quick Reference

| Command | Description |
|---------|-------------|
| `docker-compose up -d` | Start all services |
| `docker-compose down` | Stop all services |
| `docker-compose logs -f` | View logs |
| `docker-compose ps` | List containers |
| `docker-compose restart` | Restart services |
| `docker-compose build` | Rebuild images |
| `make up` | Start services (if using Makefile) |
| `make logs` | View logs |
| `make down` | Stop services |

## Support

- Documentation: [README.md](README.md)
- API Docs: [API_DOCUMENTATION.md](API_DOCUMENTATION.md)
- Issues: Check logs first, then review troubleshooting section

---

Happy Hunting! 🔍
