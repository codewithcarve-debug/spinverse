# Spinverse Backend

FastAPI + PostgreSQL + SQLAlchemy + Alembic + JWT.

## Setup

1. Create a PostgreSQL database named `spinverse_db`.
2. Create a virtual environment and activate it.
3. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

4. Copy `.env.example` to `.env` and update `DATABASE_URL` and `SECRET_KEY`.
   Generate a secret with:

   ```bash
   python -c "import secrets; print(secrets.token_urlsafe(48))"
   ```

5. Create and apply the initial migration:

   ```bash
   alembic revision --autogenerate -m "create users table"
   alembic upgrade head
   ```

6. Start the API:

   ```bash
   uvicorn main:app --reload
   ```

Open http://127.0.0.1:8000/docs

## Endpoints

- `POST /api/users/register`
- `POST /api/users/login`
- `GET /api/users/me` (Bearer token)
- `PUT /api/users/me` (Bearer token)
- `GET /api/users/` (ADMIN Bearer token)

New registrations always receive the `USER` role. Promote an account to admin manually in PostgreSQL:

```sql
UPDATE users SET role = 'ADMIN' WHERE email = 'your-email@example.com';
```

`is_subscriber` is currently a flag only; payment and subscription expiry workflows are not included yet.
