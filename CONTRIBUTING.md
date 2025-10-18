# Contributing to CertHunt

Thank you for your interest in contributing to CertHunt! This document provides guidelines and instructions for contributing.

## Getting Started

### Prerequisites
- Docker and Docker Compose
- Python 3.11+ (for local backend development)
- Node.js 20+ (for local frontend development)
- Git

### Setting Up Development Environment

1. **Fork and Clone**
   ```bash
   git clone https://github.com/yourusername/certhunt.git
   cd certhunt
   ```

2. **Start Services**
   ```bash
   docker-compose up -d
   ```

3. **Backend Development**
   ```bash
   cd backend
   python -m venv venv
   source venv/bin/activate  # Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```

4. **Frontend Development**
   ```bash
   cd frontend
   npm install
   npm run dev
   ```

## Development Workflow

### 1. Create a Branch
```bash
git checkout -b feature/your-feature-name
# or
git checkout -b fix/your-bug-fix
```

### 2. Make Changes
- Write clean, readable code
- Follow existing code style
- Add comments for complex logic
- Update documentation if needed

### 3. Test Your Changes
```bash
# Backend tests (when implemented)
cd backend
pytest

# Frontend tests (when implemented)
cd frontend
npm test
```

### 4. Commit Your Changes
```bash
git add .
git commit -m "feat: add new feature"
# or
git commit -m "fix: resolve bug"
```

**Commit Message Format:**
- `feat:` - New feature
- `fix:` - Bug fix
- `docs:` - Documentation changes
- `style:` - Code style changes (formatting, etc.)
- `refactor:` - Code refactoring
- `test:` - Adding or updating tests
- `chore:` - Maintenance tasks

### 5. Push and Create PR
```bash
git push origin feature/your-feature-name
```

Then create a Pull Request on GitHub.

## Code Style Guidelines

### Python (Backend)
- Follow PEP 8
- Use type hints
- Maximum line length: 100 characters
- Use docstrings for functions and classes

**Example:**
```python
from typing import Optional

def get_certificate(cert_id: int) -> Optional[Certificate]:
    """
    Retrieve a certificate by ID.

    Args:
        cert_id: The certificate ID

    Returns:
        Certificate object or None if not found
    """
    return db.query(Certificate).filter(Certificate.id == cert_id).first()
```

### TypeScript/React (Frontend)
- Use TypeScript for type safety
- Functional components with hooks
- Use meaningful variable names
- Follow React best practices

**Example:**
```typescript
interface Certificate {
  id: number;
  domain: string;
  issuer: string;
}

export default function CertificateCard({ certificate }: { certificate: Certificate }) {
  return (
    <div className="card">
      <h3>{certificate.domain}</h3>
      <p>{certificate.issuer}</p>
    </div>
  );
}
```

## Project Structure

```
certhunt/
├── backend/
│   ├── app/
│   │   ├── routers/        # API endpoints
│   │   ├── worker/         # Background tasks
│   │   ├── models.py       # Database models
│   │   ├── schemas.py      # Pydantic schemas
│   │   └── main.py         # FastAPI app
│   └── tests/              # Backend tests
├── frontend/
│   ├── src/
│   │   ├── app/           # Next.js pages
│   │   ├── components/    # React components
│   │   └── lib/          # Utilities
│   └── __tests__/         # Frontend tests
└── docs/                  # Additional documentation
```

## Adding New Features

### Backend API Endpoint

1. Create schema in `backend/app/schemas.py`
2. Add model if needed in `backend/app/models.py`
3. Create route in `backend/app/routers/`
4. Update API documentation

### Frontend Page

1. Create page in `frontend/src/app/`
2. Create components in `frontend/src/components/`
3. Add API calls in `frontend/src/lib/api.ts`
4. Update navigation if needed

### Search Operator

1. Update `_build_query` in `backend/app/elasticsearch_client.py`
2. Add documentation in README.md
3. Update search help in frontend

## Testing

### Backend Testing (Pytest)
```python
# tests/test_search.py
def test_search_by_domain(client):
    response = client.post(
        "/api/v1/search",
        json={"query": "domain:example.com"}
    )
    assert response.status_code == 200
    assert "results" in response.json()
```

### Frontend Testing (Jest/React Testing Library)
```typescript
// __tests__/SearchPage.test.tsx
import { render, screen } from '@testing-library/react';
import SearchPage from '@/app/search/page';

test('renders search input', () => {
  render(<SearchPage />);
  const searchInput = screen.getByPlaceholderText(/search/i);
  expect(searchInput).toBeInTheDocument();
});
```

## Documentation

When adding features, update:
- README.md - Main documentation
- API_DOCUMENTATION.md - API endpoints
- DEPLOYMENT.md - Deployment steps if changed
- Code comments - Explain complex logic

## Pull Request Guidelines

### Before Submitting
- [ ] Code follows style guidelines
- [ ] Tests pass (when implemented)
- [ ] Documentation updated
- [ ] Commits are clean and descriptive
- [ ] No sensitive data (keys, passwords)

### PR Description Template
```markdown
## Description
Brief description of changes

## Type of Change
- [ ] Bug fix
- [ ] New feature
- [ ] Breaking change
- [ ] Documentation update

## Testing
How was this tested?

## Screenshots (if applicable)
Add screenshots for UI changes

## Checklist
- [ ] Code follows style guidelines
- [ ] Self-review completed
- [ ] Documentation updated
- [ ] No breaking changes
```

## Common Tasks

### Adding a New Search Operator

1. **Update Elasticsearch query builder**
   ```python
   # backend/app/elasticsearch_client.py
   elif operator == "newoperator":
       must_clauses.append({"term": {"field": value}})
   ```

2. **Add documentation**
   ```markdown
   # README.md
   - `newoperator:value` - Description
   ```

3. **Update frontend help**
   ```tsx
   // frontend/src/app/search/page.tsx
   <span className="operator-badge">newoperator:value</span>
   ```

### Adding a New API Endpoint

1. **Create schema**
   ```python
   # backend/app/schemas.py
   class NewFeatureRequest(BaseModel):
       field: str
   ```

2. **Create route**
   ```python
   # backend/app/routers/new_feature.py
   @router.post("/new-feature")
   async def new_feature(request: NewFeatureRequest):
       # Implementation
       pass
   ```

3. **Add to main app**
   ```python
   # backend/app/main.py
   app.include_router(new_feature.router, prefix="/api/v1")
   ```

4. **Update frontend API client**
   ```typescript
   // frontend/src/lib/api.ts
   export const newFeatureAPI = {
     doSomething: (data) => api.post('/new-feature', data)
   };
   ```

## Database Migrations

When changing models:

1. **Create migration**
   ```bash
   cd backend
   alembic revision --autogenerate -m "Add new field"
   ```

2. **Review migration**
   Check generated file in `backend/alembic/versions/`

3. **Apply migration**
   ```bash
   alembic upgrade head
   ```

4. **Update in Docker**
   Add to docker-compose.yml or Dockerfile

## Performance Considerations

- Use async/await for I/O operations
- Implement caching for expensive queries
- Add database indexes for frequently queried fields
- Optimize Elasticsearch queries
- Use pagination for large result sets

## Security Considerations

- Never commit sensitive data
- Validate all user inputs
- Use parameterized queries
- Implement rate limiting
- Keep dependencies updated
- Follow OWASP guidelines

## Getting Help

- Check existing issues on GitHub
- Read documentation (README.md, API_DOCUMENTATION.md)
- Ask questions in GitHub Discussions
- Join our community chat (if available)

## Code Review Process

1. Submit PR with clear description
2. Maintainers review code
3. Address feedback
4. PR is approved and merged

## License

By contributing, you agree that your contributions will be licensed under the MIT License.

## Questions?

Feel free to open an issue or reach out to maintainers.

---

Thank you for contributing to CertHunt! 🎉
