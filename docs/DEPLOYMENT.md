# Deployment (HTTPS for viva)

The architecture is portable (NFR-12): SQLite or PostgreSQL, Windows/Linux/macOS.

## Option A — Render / Railway

1. Create a PostgreSQL database.
2. Backend web service:
   - Root: `backend`
   - Build: `pip install -r requirements.txt && python manage.py migrate && python manage.py collectstatic --noinput`
   - Start: `gunicorn ars.wsgi:application`
   - Env: `DJANGO_SECRET_KEY`, `DJANGO_DEBUG=False`, `DJANGO_ALLOWED_HOSTS=<host>`, `DATABASE_URL`, `FRONTEND_URL`, `CORS_ALLOWED_ORIGINS`, SMTP settings
3. Static frontend:
   - Root: `frontend`
   - Build: `npm install && npm run build`
   - Publish `dist/`
   - `VITE_API_URL=https://<backend-host>/api`
4. Enable the platform HTTPS certificate (NFR HTTPS).

Celery on free tiers often sleeps. Keep **Run reminder job** for the viva.

## Option B — Docker on a VPS

```bash
cp backend/.env.example backend/.env
# set DJANGO_DEBUG=False, SECRET_KEY, ALLOWED_HOSTS, DATABASE_URL via compose
docker compose up --build -d
```

Put nginx or Caddy in front with Let’s Encrypt.

## Backups

`python manage.py backup_db` writes a timestamped file under `backend/backups/`. Celery beat can call this daily when Redis is available.
