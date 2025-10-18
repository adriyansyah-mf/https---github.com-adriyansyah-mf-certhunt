# CertHunt API Documentation

## Base URL
```
http://localhost:8000/api/v1
```

## Authentication

CertHunt uses JWT (JSON Web Token) for authentication.

### Register
```http
POST /auth/register
Content-Type: application/json

{
  "email": "user@example.com",
  "username": "username",
  "password": "password123"
}
```

**Response:**
```json
{
  "id": 1,
  "email": "user@example.com",
  "username": "username",
  "is_active": true,
  "created_at": "2024-01-01T00:00:00Z"
}
```

### Login
```http
POST /auth/login/json
Content-Type: application/json

{
  "email": "user@example.com",
  "password": "password123"
}
```

**Response:**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

### Get Current User
```http
GET /auth/me
Authorization: Bearer <token>
```

**Response:**
```json
{
  "id": 1,
  "email": "user@example.com",
  "username": "username",
  "is_active": true,
  "created_at": "2024-01-01T00:00:00Z"
}
```

## Search

### Search Certificates
```http
POST /search
Content-Type: application/json
Authorization: Bearer <token> (optional)

{
  "query": "domain:example.com",
  "page": 1,
  "page_size": 20,
  "sort_by": "created_at",
  "sort_order": "desc"
}
```

**Query Operators:**

| Operator | Description | Example |
|----------|-------------|---------|
| `domain:` | Exact domain match | `domain:example.com` |
| `subdomain:` | Subdomain search | `subdomain:*.example.com` |
| `issuer:` | Certificate issuer | `issuer:"Let's Encrypt"` |
| `wildcard:` | Filter wildcard certs | `wildcard:true` |
| `date:` | Date range | `date:2024-01-01..2024-12-31` |
| `org:` | Organization | `org:"Company Name"` |

**Complex Query Examples:**
```
domain:example.com wildcard:true
issuer:"Let's Encrypt" date:2024-01-01..2024-12-31
subdomain:*.google.com wildcard:true
```

**Response:**
```json
{
  "total": 1234,
  "page": 1,
  "page_size": 20,
  "search_time_ms": 45,
  "results": [
    {
      "id": 1,
      "domain": "example.com",
      "all_domains": ["example.com", "www.example.com"],
      "issuer": "Let's Encrypt",
      "subject": "example.com",
      "not_before": "2024-01-01T00:00:00Z",
      "not_after": "2024-04-01T00:00:00Z",
      "serial_number": "abc123",
      "fingerprint": "sha256hash",
      "is_wildcard": false,
      "created_at": "2024-01-01T00:00:00Z"
    }
  ]
}
```

### Get Search History
```http
GET /search/history?limit=20
Authorization: Bearer <token>
```

**Response:**
```json
[
  {
    "id": 1,
    "query": "domain:example.com",
    "results_count": 10,
    "search_time_ms": 45,
    "created_at": "2024-01-01T00:00:00Z"
  }
]
```

## Certificates

### Get Latest Certificates
```http
GET /certificates/latest?limit=50
```

**Response:**
```json
[
  {
    "id": 1,
    "domain": "example.com",
    "all_domains": ["example.com", "www.example.com"],
    "issuer": "Let's Encrypt",
    "is_wildcard": false,
    "created_at": "2024-01-01T00:00:00Z"
  }
]
```

### Get Certificate by ID
```http
GET /certificates/{id}
```

**Response:**
```json
{
  "id": 1,
  "domain": "example.com",
  "all_domains": ["example.com", "www.example.com"],
  "issuer": "Let's Encrypt",
  "subject": "example.com",
  "not_before": "2024-01-01T00:00:00Z",
  "not_after": "2024-04-01T00:00:00Z",
  "serial_number": "abc123",
  "fingerprint": "sha256hash",
  "is_wildcard": false,
  "created_at": "2024-01-01T00:00:00Z",
  "raw_data": { /* full certificate data */ }
}
```

### Get Statistics
```http
GET /certificates/stats
```

**Response:**
```json
{
  "total_certificates": 1000000,
  "total_users": 500,
  "certificates_today": 5000,
  "certificates_this_week": 35000,
  "unique_domains": 800000,
  "wildcard_certificates": 150000
}
```

## Health Check

### Check API Health
```http
GET /health
```

**Response:**
```json
{
  "status": "healthy",
  "redis": true,
  "elasticsearch": true
}
```

## Error Responses

All error responses follow this format:

```json
{
  "detail": "Error message describing what went wrong"
}
```

**Common HTTP Status Codes:**
- `200` - Success
- `201` - Created
- `400` - Bad Request
- `401` - Unauthorized
- `404` - Not Found
- `422` - Validation Error
- `500` - Internal Server Error

## Rate Limiting

- General API: 10 requests/second per IP
- Search endpoint: 5 requests/second per IP
- Burst allowance: 20 requests (general), 10 requests (search)

## Pagination

All list endpoints support pagination:
- `page` - Page number (starts at 1)
- `page_size` - Items per page (max 100)

## Best Practices

1. **Authentication**: Include the JWT token in the Authorization header for authenticated endpoints
2. **Caching**: Results are cached for 5 minutes. Same queries will return faster
3. **Search**: Use specific operators for better performance
4. **Rate Limiting**: Implement client-side rate limiting to avoid hitting limits
5. **Error Handling**: Always handle errors gracefully

## Code Examples

### Python
```python
import requests

# Login
response = requests.post(
    "http://localhost:8000/api/v1/auth/login/json",
    json={"email": "user@example.com", "password": "password"}
)
token = response.json()["access_token"]

# Search
response = requests.post(
    "http://localhost:8000/api/v1/search",
    headers={"Authorization": f"Bearer {token}"},
    json={"query": "domain:example.com", "page": 1, "page_size": 20}
)
results = response.json()
```

### JavaScript
```javascript
// Login
const loginResponse = await fetch('http://localhost:8000/api/v1/auth/login/json', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({ email: 'user@example.com', password: 'password' })
});
const { access_token } = await loginResponse.json();

// Search
const searchResponse = await fetch('http://localhost:8000/api/v1/search', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
    'Authorization': `Bearer ${access_token}`
  },
  body: JSON.stringify({ query: 'domain:example.com', page: 1, page_size: 20 })
});
const results = await searchResponse.json();
```

### cURL
```bash
# Login
TOKEN=$(curl -X POST http://localhost:8000/api/v1/auth/login/json \
  -H "Content-Type: application/json" \
  -d '{"email":"user@example.com","password":"password"}' \
  | jq -r '.access_token')

# Search
curl -X POST http://localhost:8000/api/v1/search \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"query":"domain:example.com","page":1,"page_size":20}'
```

## Interactive API Documentation

Visit `http://localhost:8000/docs` for interactive Swagger UI documentation where you can test all endpoints.
