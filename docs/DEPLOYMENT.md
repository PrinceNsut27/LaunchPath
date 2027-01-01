# LaunchPath — Deployment & Production Guide

## 1. Environment Variables Reference

Copy `.env.example` to `.env` and configure every variable before starting:

| Variable | Required | Description |
|----------|----------|-------------|
| `APP_ENV` | Yes | `development`, `staging`, or `production`. In `production`, `DEBUG=false` and a 32+ char `JWT_SECRET_KEY` are enforced. |
| `DEBUG` | Yes | Must be `false` in production. |
| `DATABASE_URL` | Yes | PostgreSQL 16 connection string (`postgresql+psycopg://user:pass@host:5432/launchpath`). |
| `JWT_SECRET_KEY` | Yes | Cryptographically random secret (`python -c "import secrets; print(secrets.token_urlsafe(48))"`). |
| `JWT_ACCESS_TOKEN_EXPIRE_MINUTES` | No | Default `120` (allowed range: `5`–`43200`). |
| `CORS_ORIGINS` | Yes | Comma-separated allowed frontend origins (e.g., `https://app.launchpath.example`). |
| `API_BASE_URL` | Yes | Backend API URL used by Streamlit (`http://backend:8000/api/v1` inside Docker). |
| `LLM_PROVIDER` | No | `mock` (default offline grounded coach), `openai`, or `gemini`. |
| `LLM_API_KEY` | If external LLM | Server-side API key (never exposed to Streamlit/browser). |
| `LLM_MODEL` | No | Optional model override (e.g., `gpt-4o-mini` or `gemini-2.0-flash`). |

---

## 2. Database Setup & Migrations (PostgreSQL 16)

1. Provision a PostgreSQL 16 database (via Docker Compose or managed Postgres such as RDS, Neon, or Supabase).
2. Run all Alembic migrations from `backend/`:
   ```bash
   cd backend
   alembic upgrade head
   ```
   This applies revisions `0001_initial_schema` through `0005_phase6_7_finance_incubation`.
3. To verify offline SQL before applying to production:
   ```bash
   alembic upgrade head --sql > migration_preview.sql
   ```

---

## 3. Production Docker Deployment

```bash
# 1. Create and secure .env
cp .env.example .env
# Edit .env: set APP_ENV=production, DEBUG=false, strong POSTGRES_PASSWORD & JWT_SECRET_KEY

# 2. Launch PostgreSQL, FastAPI (2 Uvicorn workers + migrations), and Streamlit
docker compose -f docker-compose.yml -f docker-compose.prod.yml up -d --build

# 3. Verify backend health
curl http://localhost:8000/api/v1/health

```

---

## 4. Production Hardening Checklist

- **TLS / HTTPS:** Terminate TLS in front of FastAPI (`:8000`) and Streamlit (`:8501`) using Nginx, Caddy, or a cloud load balancer.
- **Database Backups:** Enable daily automated `pg_dump` or managed point-in-time recovery (PITR).
- **Secrets Management:** Inject `DATABASE_URL`, `JWT_SECRET_KEY`, and `LLM_API_KEY` via your platform's secret manager rather than `.env` files on disk.
- **Monitoring:** Poll `GET /api/v1/health` for uptime checks; alert on `5xx` responses or `database_unavailable`.
