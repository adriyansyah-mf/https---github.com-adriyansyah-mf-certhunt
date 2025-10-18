# CertHunt - Project Summary

## Overview

CertHunt adalah platform pencarian Certificate Transparency Log yang terinspirasi dari PublicWWW. Platform ini menggunakan real-time data dari CertStream untuk mengindex dan mencari sertifikat SSL/TLS dengan fitur advanced search (dorking).

## Fitur Utama

### 1. Real-time Certificate Monitoring
- Background worker yang mendengarkan CertStream WebSocket
- Automatic indexing ke PostgreSQL dan Elasticsearch
- Processing ribuan sertifikat per menit

### 2. Advanced Search (Dorking)
Mendukung operator pencarian seperti Google:
- `domain:example.com` - Cari domain spesifik
- `subdomain:*.example.com` - Cari subdomain
- `issuer:"Let's Encrypt"` - Filter berdasarkan issuer
- `wildcard:true` - Hanya sertifikat wildcard
- `date:2024-01-01..2024-12-31` - Range tanggal
- `org:"Company"` - Cari berdasarkan organisasi

### 3. User Authentication
- Registrasi dan login dengan JWT
- Password hashing menggunakan bcrypt
- Protected routes untuk fitur user

### 4. Caching Layer
- Redis untuk caching hasil search
- Mengurangi load database hingga 80%
- TTL yang bisa dikonfigurasi

### 5. Dark Theme UI
- Modern interface dengan Tailwind CSS
- Responsive design
- User-friendly

## Arsitektur Sistem

```
┌─────────────┐
│   Next.js   │  Frontend (Port 3000)
│  Frontend   │
└──────┬──────┘
       │
       │ HTTP/REST
       ▼
┌─────────────┐     ┌──────────────┐
│   FastAPI   │────▶│  PostgreSQL  │
│   Backend   │     │   Database   │
│ (Port 8000) │     └──────────────┘
└──────┬──────┘
       │
       │
       ├─────────▶ ┌──────────────┐
       │           │    Redis     │
       │           │    Cache     │
       │           └──────────────┘
       │
       └─────────▶ ┌──────────────┐
                   │Elasticsearch │
                   │    Search    │
                   └──────────────┘

┌──────────────────┐
│ CertStream Worker│
│  (Background)    │
└────────┬─────────┘
         │
         │ WebSocket
         ▼
   CertStream.io
```

## Tech Stack

### Backend
- **FastAPI**: Modern Python web framework dengan async support
- **SQLAlchemy**: ORM untuk PostgreSQL
- **Pydantic**: Data validation dan serialization
- **python-jose**: JWT token handling
- **passlib**: Password hashing
- **certstream**: Library untuk listening CertStream
- **elasticsearch-py**: Elasticsearch client
- **redis-py**: Redis client

### Frontend
- **Next.js 14**: React framework dengan App Router
- **TypeScript**: Type-safe JavaScript
- **Tailwind CSS**: Utility-first CSS framework
- **Axios**: HTTP client
- **date-fns**: Date formatting
- **react-icons**: Icon library

### Infrastructure
- **PostgreSQL 15**: Relational database
- **Elasticsearch 8.11**: Full-text search engine
- **Redis 7**: In-memory cache
- **Docker & Docker Compose**: Containerization
- **Nginx**: Reverse proxy (production)

## Struktur Database

### Users Table
```sql
- id (PK)
- email (unique)
- username (unique)
- hashed_password
- is_active
- is_superuser
- created_at
- updated_at
```

### Certificates Table
```sql
- id (PK)
- domain
- all_domains (JSON array)
- issuer
- subject
- not_before
- not_after
- serial_number
- fingerprint (unique)
- is_wildcard
- cert_index
- raw_data (JSON)
- created_at
```

### Search_History Table
```sql
- id (PK)
- user_id
- query
- results_count
- search_time_ms
- created_at
```

## Elasticsearch Mapping

```json
{
  "domain": "keyword",
  "all_domains": "keyword",
  "issuer": "keyword",
  "subject": "text",
  "not_before": "date",
  "not_after": "date",
  "serial_number": "keyword",
  "fingerprint": "keyword",
  "is_wildcard": "boolean",
  "created_at": "date"
}
```

## API Endpoints

### Authentication
- `POST /api/v1/auth/register` - Register user
- `POST /api/v1/auth/login/json` - Login
- `GET /api/v1/auth/me` - Get current user

### Search
- `POST /api/v1/search` - Search certificates
- `GET /api/v1/search/history` - Get search history

### Certificates
- `GET /api/v1/certificates/latest` - Get latest certificates
- `GET /api/v1/certificates/{id}` - Get certificate detail
- `GET /api/v1/certificates/stats` - Get statistics

### Health
- `GET /health` - Health check

## Background Tasks

### CertStream Listener
File: `backend/app/worker/certstream_listener.py`

Fungsi:
1. Connect ke CertStream WebSocket
2. Listen untuk certificate updates
3. Parse certificate data
4. Save ke PostgreSQL
5. Index ke Elasticsearch
6. Handle errors dan reconnection

## Caching Strategy

### Search Results
- Key: `search:{query}:{page}:{page_size}:{sort_by}:{sort_order}`
- TTL: 5 minutes
- Invalidation: Manual atau TTL expired

### Latest Certificates
- Key: `latest_certs:{limit}`
- TTL: 30 seconds

### Statistics
- Key: `stats`
- TTL: 1 minute

## Security Features

1. **JWT Authentication**
   - Token-based authentication
   - Configurable expiration
   - Secure secret key

2. **Password Security**
   - Bcrypt hashing
   - Minimum 8 characters
   - No plaintext storage

3. **Input Validation**
   - Pydantic models
   - Type checking
   - SQL injection protection (ORM)

4. **CORS Configuration**
   - Configurable origins
   - Credential support

5. **Rate Limiting** (Production)
   - API: 10 req/s
   - Search: 5 req/s
   - Burst allowance

## Performance Optimizations

1. **Database Indexes**
   - Primary keys
   - Unique constraints (email, username, fingerprint)
   - Composite indexes for common queries

2. **Connection Pooling**
   - PostgreSQL: 10 connections, max_overflow 20
   - Redis: Connection reuse
   - Elasticsearch: HTTP keep-alive

3. **Async Operations**
   - FastAPI async endpoints
   - Async database operations
   - Non-blocking I/O

4. **Caching**
   - Redis for frequently accessed data
   - 5-minute TTL for search results
   - Reduced database load

## Deployment

### Development
```bash
docker-compose up -d
```

### Production
```bash
docker-compose -f docker-compose.prod.yml up -d
```

### Environment Variables
- Database credentials
- Redis URL
- Elasticsearch URL
- JWT secret key
- CORS origins

## Monitoring

### Health Checks
- Backend: `/health`
- PostgreSQL: Connection test
- Redis: PING command
- Elasticsearch: Cluster health

### Logs
- Application logs (stdout)
- Access logs (nginx)
- Error logs (stderr)
- Container logs (Docker)

## Scalability

### Horizontal Scaling
- Multiple backend instances
- Load balancer (nginx)
- Redis cluster
- Elasticsearch cluster
- Managed PostgreSQL

### Vertical Scaling
- Increase container resources
- Tune database parameters
- Optimize Elasticsearch heap
- Redis memory allocation

## Future Enhancements

1. **Advanced Features**
   - Export results (CSV, JSON)
   - Email alerts
   - Domain monitoring
   - Certificate expiration tracking

2. **Performance**
   - Query optimization
   - Database partitioning
   - CDN for static assets
   - GraphQL API

3. **Security**
   - 2FA authentication
   - API key management
   - Audit logging
   - RBAC (Role-Based Access Control)

4. **Integration**
   - Webhook notifications
   - Threat intelligence feeds
   - Third-party APIs
   - Slack/Discord notifications

## Development Workflow

1. **Local Development**
   ```bash
   # Backend
   cd backend
   python -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   uvicorn app.main:app --reload

   # Frontend
   cd frontend
   npm install
   npm run dev
   ```

2. **Testing**
   - Unit tests (pytest)
   - Integration tests
   - E2E tests (Playwright)
   - API tests (Postman/Newman)

3. **CI/CD**
   - GitHub Actions
   - Automated testing
   - Docker image building
   - Deployment automation

## Troubleshooting

### Common Issues

1. **Services won't start**
   - Check Docker resources
   - Verify port availability
   - Review logs

2. **CertStream not working**
   - Check worker logs
   - Verify WebSocket connection
   - Restart worker

3. **Search not working**
   - Check Elasticsearch health
   - Verify index creation
   - Test queries manually

4. **Performance issues**
   - Monitor resource usage
   - Check cache hit rate
   - Optimize queries
   - Scale services

## Resources

- CertStream: https://certstream.calidog.io/
- FastAPI: https://fastapi.tiangolo.com/
- Next.js: https://nextjs.org/
- Elasticsearch: https://www.elastic.co/
- PostgreSQL: https://www.postgresql.org/
- Redis: https://redis.io/

## License

MIT License - See LICENSE file for details

## Contributing

Contributions welcome! See README.md for guidelines.

---

Built with ❤️ by the security community
