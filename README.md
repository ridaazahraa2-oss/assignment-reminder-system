# Assignment Reminder System (ARS)

University of Southern Punjab — BS Computer Science, FYDP-II.

## 1. Project title and brief description

**Title:** Assignment Reminder System (ARS)

ARS is a web application for university classes. A teacher creates a class and shares a join code. Students join the class, see their work, and receive colour-coded deadline reminders. The system also supports quizzes, announcements, a class forum, private messages, course materials, and a gradebook.

Each student assignment is given a priority and a rule-based time estimate. Reminders change colour as the deadline approaches. Teachers publish assignments and quizzes; students submit files before the deadline.

## 2. Tools, technologies, and software used

| Layer | Technology |
|---|---|
| Frontend | React 19, Vite 8, React Router 7, Bootstrap 5, React-Bootstrap, Chart.js, Axios, date-fns |
| Backend | Python 3.12, Django 5.2, Django REST Framework, SimpleJWT |
| Database | SQLite 3 for local use; PostgreSQL 16 when running with Docker |
| Background jobs | Celery 5 and Redis 7 (optional). A `run_reminders` command works without them |
| Web server | Django development server locally; Gunicorn and nginx in Docker |
| Other libraries | django-cors-headers, django-filter, WhiteNoise, ReportLab, Pillow, python-dotenv, psycopg2 |
| Container option | Docker Compose (PostgreSQL, Redis, backend, Celery worker, Celery beat, frontend) |

Authentication uses JSON Web Tokens. An access token lasts 24 hours.

## 3. System requirements and prerequisites

Install these before setup:

- **Operating system:** Windows 10/11, or Linux / macOS
- **Python:** 3.12 (3.11 or newer also works for local development)
- **Node.js:** 22 LTS, with npm
- **Disk space:** about 1 GB after Python and Node packages are installed
- **RAM:** 4 GB minimum; 8 GB if Docker is used
- **Browser:** a current Chrome, Edge, or Firefox
- **Optional:** Docker Desktop, if you want PostgreSQL, Redis, and Celery together
- **Optional:** Git, only if you clone the project instead of copying the folder

Redis is not required for the demonstration. Reminder generation can be run by hand with `python manage.py run_reminders`.

Email (password reset) needs a Resend SMTP password in `backend/.env`. The application runs without it; reset mail is skipped until that value is set.

## 4. Step-by-step installation and configuration

These steps use Windows PowerShell and the project folder `C:\USP\ARS`. On another machine, use the folder where the project was copied.

**4.1 Create the backend environment file**

```powershell
cd C:\USP\ARS
copy backend\.env.example backend\.env
```

The example file is already set for local SQLite. Leave `DATABASE_URL=sqlite:///db.sqlite3` unless you are using PostgreSQL.

**4.2 Create and activate a Python virtual environment**

```powershell
cd C:\USP\ARS
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

If `py -3.12` is not found, install Python 3.12 from [python.org](https://www.python.org/downloads/) and run the command again. On Linux or macOS:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
```

**4.3 Install backend and frontend packages**

See section 5.

**4.4 Apply migrations and load the demo database**

See section 6.

**4.5 Frontend API address**

`frontend/.env.example` sets `VITE_API_URL=/api`. The Vite dev server proxies `/api` and `/media` to `http://127.0.0.1:8000`, so no extra frontend `.env` file is required for local use. To point a production build at another host, copy the example and set the full API URL:

```powershell
copy frontend\.env.example frontend\.env
```

Then change `VITE_API_URL` to the backend address, for example `https://your-host/api`.

## 5. Required dependencies and how to install them

**5.1 Backend (Python)**

From the activated virtual environment:

```powershell
cd C:\USP\ARS\backend
python -m pip install --upgrade pip
pip install -r requirements.txt
```

`backend/requirements.txt` installs:

- Django 5.1–5.2
- djangorestframework, djangorestframework-simplejwt
- django-cors-headers, django-filter
- psycopg2-binary (PostgreSQL driver)
- celery, redis
- gunicorn, whitenoise
- reportlab, Pillow, python-dotenv

**5.2 Frontend (Node)**

```powershell
cd C:\USP\ARS\frontend
npm install
```

This reads `frontend/package.json` and installs React, Vite, Bootstrap, Chart.js, Axios, React Router, and the other packages listed there.

**5.3 Optional Docker images**

If you use section 7.2, Docker Compose downloads PostgreSQL 16, Redis 7, and builds the backend and frontend images. No separate `pip` or `npm` step is required in that mode.

## 6. Database setup and configuration

ARS does not use a separate public dataset. All project data lives in the application database: users, departments, subjects, classes, assignments, submissions, quizzes, messages, materials, grades, and notifications.

**6.1 Local database (SQLite) — default**

`backend/.env` should contain:

```text
DATABASE_URL=sqlite:///db.sqlite3
```

Django creates the file `backend/db.sqlite3` when migrations run. From `backend`, with the virtual environment active:

```powershell
cd C:\USP\ARS\backend
python manage.py migrate
python manage.py seed_demo
```

- `migrate` creates every table.
- `seed_demo` loads a demo admin, teacher, student, department, subject, class, assignment, quiz, announcement, and course material.

Demo accounts after seeding:

| Role | Email | Password | Sign-in page |
|---|---|---|---|
| Admin | admin@ars.edu | Admin123! | http://localhost:5173/admin-login |
| Teacher | teacher@ars.edu | Teacher123! | http://localhost:5173 |
| Student | student@ars.edu | Student123! | http://localhost:5173 |

To create another administrator:

```powershell
python manage.py createsuperuser
```

A timestamped copy of the database can be saved with:

```powershell
python manage.py backup_db
```

Backups are written to `backend/backups/`.

**6.2 PostgreSQL (Docker)**

`docker-compose.yml` starts PostgreSQL with this database:

| Setting | Value |
|---|---|
| Database name | ars |
| User | ars |
| Password | ars |
| Host inside Compose | db |
| Port on the machine | 5432 |
| URL used by the backend container | `postgres://ars:ars@db:5432/ars` |

Compose sets `DATABASE_URL` for the backend, Celery worker, and Celery beat. Data is stored in the Docker volume `pgdata`.

After the stack is up, load tables and demo rows:

```powershell
docker compose exec backend python manage.py migrate
docker compose exec backend python manage.py seed_demo
```

**6.3 What to copy onto the submission USB**

Include `backend/db.sqlite3` after `migrate` and `seed_demo` have been run once on the development machine. That file is the complete project database for local demonstration. If the file is missing, section 6.1 recreates it.

## 7. Step-by-step instructions for running the project

**7.1 Local run (recommended for the viva)**

Use two terminals.

Terminal 1 — API:

```powershell
cd C:\USP\ARS
.\.venv\Scripts\Activate.ps1
cd backend
python manage.py runserver
```

Leave this running. The API is at http://127.0.0.1:8000.

Terminal 2 — web app:

```powershell
cd C:\USP\ARS\frontend
npm run dev
```

Open http://localhost:5173 and sign in with a demo account from section 6.1.

To generate deadline reminders during a demonstration, in a third terminal (virtual environment active, current directory `backend`):

```powershell
python manage.py run_reminders
```

**7.2 Docker run (PostgreSQL, Redis, Celery)**

Docker Desktop must be running.

```powershell
cd C:\USP\ARS
copy backend\.env.example backend\.env
docker compose up --build
```

Then, in another terminal:

```powershell
cd C:\USP\ARS
docker compose exec backend python manage.py migrate
docker compose exec backend python manage.py seed_demo
```

Open http://localhost:5173. The page is served by nginx and proxies `/api` to the backend. Stop the stack with `Ctrl+C`, then `docker compose down`.

**7.3 Useful checks**

```powershell
cd C:\USP\ARS\backend
python manage.py test accounts.tests
```

| Area | URL prefix |
|---|---|
| Auth | `/api/auth/` |
| Classes | `/api/classes/` |
| Assignments | `/api/assignments/` |
| Notifications | `/api/notifications/` |
| Analytics | `/api/analytics/` |

Further guides:

- [User manual](docs/USER_MANUAL.md)
- [Viva demo script](docs/VIVA_DEMO_SCRIPT.md)
- [Deployment](docs/DEPLOYMENT.md)
- [USB packing checklist](docs/FYDP_II_SUBMISSION.md)
- [FYDP-II final report](docs/fydp/FYDP-II_Final_Report.pdf)
- [FYDP-I SRS](docs/fydp/FYDP-I_SRS.pdf)
- [Project allocation form](docs/fydp/Project_Allocation_Form.pdf)
- [Progress report](docs/fydp/Progress_Report.pdf)
- Postman collection: [docs/postman/ARS.postman_collection.json](docs/postman/ARS.postman_collection.json)
