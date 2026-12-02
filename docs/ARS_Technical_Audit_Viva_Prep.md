# Technical Audit & FYP Viva Preparation

**Project:** Assignment Reminder System (ARS)  
**Institution:** University of Southern Punjab — BS Computer Science (FYDP-II)  
**Source inspected:** `C:\USP\ARS` (`backend/`, `frontend/`, `docs/`, `README.md`)  
**Audit type:** Read-only inspection of existing implementation  
**Date of this document:** 3 December 2026  

> Secrets (passwords, API keys, tokens, `.env` values) are **not** included. Environment **variable names** may appear; never commit real secret values into this file.

---

## Critical finding (viva risk)

**There is no ILIAS LMS integration in this codebase.**

| Claim | Verified from source? |
|---|---|
| Informal title: “Assignment Reminder System using ILIAS LMS” | **Not supported** by code or official project docs |
| Official title (`README.md`, Project Allocation Form) | **Assignment Reminder System (ARS)** |
| Connector / import from ILIAS, Moodle, or Canvas | **Out of scope** (allocation docs); **no code found** |
| Assignment data source | **Local Django database** (teacher-created), not ILIAS |

A search for `ILIAS` / `ilias` in project documentation and application source returned **no matches**.

**Recommended viva pitch:** Present ARS as a **standalone class web application** with priority-aware, colour-coded deadline reminders—not as an ILIAS plugin.

---

# 1. Technology stack analysis

## 1.1 Frontend (actually used)

| Technology | What it is | Why used here | Where confirmed |
|---|---|---|---|
| **React 19** | UI library | SPA for dashboards, forms, reminders | `frontend/package.json`, `frontend/src/*.jsx` |
| **Vite 8** | Build tool / dev server | Bundling; proxies `/api` and `/media` to Django | `frontend/vite.config.js` |
| **React Router 7** | Client-side routing | Role-based pages | `frontend/src/App.jsx` |
| **Bootstrap 5** + **React-Bootstrap** | UI / CSS framework | Layout, cards, forms, alerts | `package.json`, page imports |
| **Axios** | HTTP client | JWT API calls | `frontend/src/api/client.js` |
| **Chart.js** + **react-chartjs-2** | Charts | Reports | `package.json`, `Reports.jsx` |
| **date-fns** | Date helpers | Deadline / countdown UX | dependency + UI usage |
| **oxlint** | Linter (dev only) | `npm run lint` | `package.json` — not runtime |

Custom styling: `frontend/src/index.css` (in addition to Bootstrap).

## 1.2 Backend (actually used)

| Technology | What it is | Why used here | Where confirmed |
|---|---|---|---|
| **Python** (README: 3.12) | Language | Server logic | `README.md`, `manage.py` |
| **Django 5.1–5.2** | Web framework | Apps, ORM, admin, custom user | `backend/requirements.txt`, `ars/settings.py` |
| **Django REST Framework** | REST API layer | All `/api/...` endpoints | views/serializers across apps |
| **djangorestframework-simplejwt** | JWT auth | Access + refresh tokens | `settings.py`, `accounts/views.py` |
| **django-cors-headers** | CORS | Allow Vite origin | `settings.py` |
| **django-filter** | Filtering | Configured in DRF settings | `settings.py` |
| **python-dotenv** | Env loading | Load `backend/.env` | `settings.py` |
| **WhiteNoise** | Static files | Serve static in Docker / non-debug | middleware in `settings.py` |
| **Pillow** | Image processing | Avatar uploads | `User.avatar`, `requirements.txt` |
| **ReportLab** | PDF generation | Analytics PDF download | `analytics/pdf.py` |
| **Gunicorn** | WSGI server | Docker backend process | `docker-compose.yml` |

## 1.3 Database

| Mode | Engine | Confirmed by |
|---|---|---|
| Default / USB demo | **SQLite 3** (`backend/db.sqlite3`) | Default `DATABASE_URL` in settings; submission DB README |
| Docker Compose | **PostgreSQL 16** (database name `ars`) | `docker-compose.yml` (`postgres:16-alpine`) |
| Postgres driver | **psycopg2-binary** | `requirements.txt` (needed for Postgres mode) |

Exact SQLite library version string was not queried from the live binary in this audit.

## 1.4 Background jobs, email, third-party integrations

| Technology | In dependencies / config? | Required for demo? | Evidence |
|---|---|---|---|
| **Celery 5** + **Redis 7** | Yes | **Optional** | `ars/celery.py`, beat schedule; README: `run_reminders` works without Redis |
| **SMTP / Resend** | Env names configured | Optional; in-app reminders work without mail | `EMAIL_*` in settings / `.env.example` |
| **Google Sheets CSV export** | Yes | Needed for sheet-based registration | `accounts/sheet_lookup.py`; `STUDENT_SHEET_ID`, `TEACHER_SHEET_ID` |
| **ILIAS** | No | No | No implementation found |

## 1.5 Package managers and deployment tools

- **pip** + `backend/requirements.txt`
- **npm** + `frontend/package.json` / `package-lock.json`
- **Docker Compose** (`docker-compose.yml`, `docker-compose.usb.yml`)
- Dockerfiles: `backend/Dockerfile`, `frontend/Dockerfile`

## 1.6 Installed vs actually used

| Category | Items |
|---|---|
| **Used heavily** | React, Vite, Bootstrap, Axios, Django, DRF, SimpleJWT, SQLite (local) |
| **Implemented but optional at viva** | Celery, Redis, Celery Beat, PostgreSQL, SMTP email |
| **Dev-only** | oxlint, Vite React type packages |
| **Not used** | ILIAS APIs, Moodle/Canvas importers, SMS/push |

---

# 2. Project architecture

## 2.1 Overall architecture

**SPA client + REST API + relational database**, with optional background workers.

```
Browser (React / Vite, port 5173)
        │  HTTP JSON + Authorization: Bearer <JWT>
        ▼
Django REST API (project package `ars`, port 8000)
        │
        ├── SQLite (default)  OR  PostgreSQL (Docker)
        ├── Optional: Celery worker + Celery beat + Redis
        │     (reminders every 15 min, overdue every 10 min, daily backup)
        ├── Optional: SMTP (password reset + reminder email copy)
        └── Google Sheets CSV (registration lookup only — not assignment store)
```

This is **not** an ILIAS-integrated architecture. Assignments are created inside ARS and stored in the local database.

## 2.2 Important folders and files

| Path | Role |
|---|---|
| `frontend/src/pages/` | UI screens |
| `frontend/src/api/client.js` | Axios instance + JWT injection |
| `frontend/src/context/AuthContext.jsx` | Login session state |
| `frontend/src/App.jsx` | Routes |
| `backend/ars/settings.py` | Apps, DB, JWT, email, Celery, sheets |
| `backend/ars/urls.py` | API route mounting |
| `backend/accounts/` | Users, auth, Google Sheet lookup, admin users |
| `backend/classrooms/` | Departments, subjects, classes, enrolments |
| `backend/assignments/` | Assignments, submissions, estimates, overdue |
| `backend/notifications/` | Severity, reminder generation, notification API |
| `backend/analytics/` | Chart stats, PDF, backup task |
| `backend/quizzes/` | Quizzes and attempts |
| `backend/communication/` | Announcements, forum, messages |
| `backend/content/` | Course materials |
| `backend/gradebook/` | Gradebook view / comments |
| `docs/fydp/` | Report content / builders |
| `submission/` | Packaged FYDP / USB copies |

## 2.3 Component communication

1. React calls `/api/...` (Vite proxies to `http://127.0.0.1:8000` in development).
2. DRF authenticates with SimpleJWT.
3. Views enforce roles (`student` / `teacher` / `admin`) and class ownership helpers.
4. ORM reads/writes SQLite or PostgreSQL.
5. Reminder jobs call `notifications.services.generate_reminders()` (Celery, management command, or demo API).

## 2.4 How assignment information is retrieved

1. Teacher creates an assignment: `POST /api/assignments/teacher/`.
2. Server fans out one `StudentAssignment` per enrolled student (`_fan_out` in `assignments/views.py`).
3. Student lists personal rows: `GET /api/assignments/student/`.
4. **No fetch from ILIAS or any external LMS.**

## 2.5 How reminders are generated and delivered

Function: `notifications.services.generate_reminders()`

1. Calls `assignments.services.mark_overdue()`.
2. Iterates `StudentAssignment` rows that are not `submitted` or `completed`.
3. Computes severity from time-to-deadline and priority lift (`compute_severity`).
4. Skips if `ReminderLog` already has that `(student_assignment, severity)`.
5. Creates in-app `Notification` (`channel=in_app`).
6. If `user.email_notifications` is true, sends email (`send_mail`, `fail_silently=True`) and may also store an email-channel notification.
7. Writes `ReminderLog` and increments created count.

**Triggers:**

- Celery Beat: every 15 minutes (`notifications.tasks.generate_reminders`) — if Redis/Celery running  
- Management command: `python manage.py run_reminders`  
- Demo API: `POST /api/notifications/run/` (teacher / admin / staff)

**Severity rules (`compute_severity`):**

| Hours remaining | Base severity |
|---|---|
| &lt; 0 | No “future” severity (overdue handled separately as `overdue`) |
| ≤ 24 | `high` |
| ≤ 72 (3 days) | `medium` |
| ≤ 168 (7 days) | `low` |
| &gt; 168 | No reminder yet |

If student priority is `high`, severity is lifted one step (`low→medium`, `medium→high`).

## 2.6 Request–response lifecycle (practical example)

**Student logs in → views upcoming assignments → receives a reminder**

1. **Login UI** (`Login.jsx`) posts email/password to `POST /api/auth/login/`.
2. **LoginView** checks lockout, password, and activity; returns JWT access + refresh + user JSON.
3. **AuthContext** stores `ars_access` and `ars_refresh` in `localStorage`.
4. Router sends the student to `/student` (`homeFor` in `auth/permissions.js`).
5. **StudentDashboard** calls `GET /api/assignments/student/` with `Authorization: Bearer …`.
6. **StudentAssignmentListView** marks overdue rows, applies filters/ordering, returns personal assignment cards (title, subject, deadline, priority, estimate, status).
7. Teacher/admin runs the reminder job (or Celery runs on schedule).
8. **generate_reminders** inserts `Notification` (+ optional email).
9. Student opens **Reminders** → `GET /api/notifications/` → unread count + severity-coloured cards; can mark one/all read.

---

# 3. Database analysis

## 3.1 Database identity

| Item | Value |
|---|---|
| Default engine | SQLite 3 |
| Default file | `backend/db.sqlite3` |
| Docker engine | PostgreSQL 16 |
| Docker DB name | `ars` |
| ORM | Django models / migrations |

Django also creates framework tables (`django_migrations`, `django_session`, `django_admin_log`, auth groups/permissions, contenttypes, etc.). Below focuses on **application models**. Default table names follow `app_label_modelname` (no custom `db_table` found).

## 3.2 Application tables (model inventory)

### Accounts — `User` (`accounts_user`)

- **PK:** `id`
- **Important columns:** `email` (unique), `name`, `role` (`student` / `teacher` / `admin`), `registration_number` (unique, nullable), `avatar`, `failed_login_count`, `locked_until`, `email_notifications`, `perm_manage_users`, `perm_manage_all_classes`, `perm_view_reports`, `is_active`, `is_staff`, password hash, `date_joined`
- **Notes:** Custom user model (`AUTH_USER_MODEL = accounts.User`). Users stored **locally**, not in ILIAS.

### Classrooms app

| Model | PK | Relationships / constraints |
|---|---|---|
| `Department` | id | unique `name`, unique numeric `code` |
| `Subject` | id | FK → Department **PROTECT**; unique `(department, name)`; unique `code` |
| `Classroom` | id | FK Subject / Department (PROTECT, nullable historically); FK teacher → User CASCADE; unique indexed `join_code` |
| `CourseSection` | id | FK Classroom CASCADE |
| `Enrollment` | id | FK student, classroom; **unique (student, classroom)** |

### Assignments app

| Model | Purpose |
|---|---|
| `Assignment` | Class assignment: title, description, deadline, `teacher_suggested_hours`, `max_score`, `allow_late`, created_by |
| `AssignmentAttachment` | Teacher-uploaded files |
| `AssignmentChangeLog` | Create/update/delete audit trail |
| `StudentAssignment` | Per-student priority, status, estimated/adjusted hours; **unique (assignment, student)** |
| `Submission` | Submission time, late flag, grade, feedback, graded_by |
| `SubmissionFile` | Uploaded PDF file(s) |

**StudentAssignment statuses:** `assigned`, `in_progress`, `submitted`, `completed`, `overdue`  
**Priorities:** `high`, `medium`, `low`

### Notifications app

| Model | Purpose |
|---|---|
| `Notification` | Title, message, severity, channel (`in_app` / `email`), `is_read`, optional FK assignment |
| `ReminderLog` | Deduplication: **unique (student_assignment, severity)** |

### Quizzes app

`Quiz`, `Question`, `Choice`, `QuizAttempt` (unique quiz + student), `AttemptAnswer` (unique attempt + question).

### Communication app

`Announcement`; `Forum` (OneToOne classroom); `ForumTopic`; `ForumPost`; `DirectMessage`.

### Content app

`Material` (file or link); `MaterialDownload`.

### Gradebook app

`GradeComment` — unique `(classroom, student)`. Weighted totals are computed in services from assignment/quiz scores rather than a separate full grade ledger table.

## 3.3 Relationships (ER description)

```
User ──< Enrollment >── Classroom ── Subject ── Department
                              │
                              ├── Assignment ──< StudentAssignment >── User (student)
                              │         │                 │
                              │         │                 ├── ReminderLog
                              │         │                 └── Submission ── SubmissionFile
                              │         └── Notification (optional FK)
                              ├── Quiz ── Question ── Choice
                              │         └── QuizAttempt ── AttemptAnswer
                              ├── Material / Announcement / Forum…
                              └── GradeComment
```

## 3.4 Practical connected example

1. Teacher `T` owns Classroom “SE-401”.
2. Student `S` has an `Enrollment` in that class.
3. Teacher creates Assignment “Lab 3” with a deadline.
4. Fan-out creates `StudentAssignment(S, Lab3, priority=medium, status=assigned)`.
5. Reminder job creates `Notification` for `S` and `ReminderLog(severity=high)` when inside 24 hours (or lifted by priority).
6. `S` submits PDF → `Submission` + `SubmissionFile`; status → `submitted`.
7. Teacher grades → grade/feedback stored; status → `completed`.

## 3.5 Local vs ILIAS data

| Data | Stored where |
|---|---|
| Users, classes, assignments, reminders | **Local DB** |
| Registration eligibility (name, email, role) | Looked up from **Google Sheets CSV** at signup, then copied into local `User` |
| ILIAS courses / ILIAS assignments | **Not used** |

## 3.6 Normalization notes

- Clear separation of users, academic catalogue, class, assignment master, per-student state, and reminder log (generally 3NF-oriented).
- Intentional denormalization: `AssignmentChangeLog.assignment_title` kept after delete; classroom may store department copied from subject on save.
- Reminder dedupe is a dedicated integrity table (`ReminderLog`), not only notification rows.

---

# 4. Functional modules

Only modules that exist in the source are listed.

## 4.1 User registration and login

| Aspect | Detail |
|---|---|
| Purpose | Create accounts from official lists; authenticate with JWT |
| Access | Public register/login; separate admin login route |
| Workflow | Enter registration number → sheet lookup → set password → tokens; login with 5-failure / 15-minute lockout |
| Tables | `accounts_user` |
| Backend | `accounts/views.py`, `accounts/serializers.py`, `accounts/sheet_lookup.py` |
| API | `/api/auth/lookup/`, `register/`, `login/`, `token/refresh/`, `forgot-password/`, `reset-password/` |
| Frontend | `Register.jsx`, `Login.jsx`, `AdminLogin.jsx`, `ForgotPassword.jsx`, `ResetPassword.jsx` |

## 4.2 User profile management

| Aspect | Detail |
|---|---|
| Purpose | Edit name, password, email notification preference; avatar supported on model |
| Access | Authenticated user |
| Tables | `accounts_user` |
| API | `/api/auth/me/`, `change-password/` |
| Frontend | `Profile.jsx` |

## 4.3 Admin functionality

| Aspect | Detail |
|---|---|
| Purpose | Manage users, departments, subjects; RBAC flags |
| Access | `role=admin` (plus permission helpers) |
| API | `/api/auth/users/`, `/api/departments/`, `/api/subjects/` |
| Frontend | `AdminUsers.jsx`, `AdminDepartments.jsx`, `AdminSubjects.jsx`, detail pages |
| Also | Django admin at `/admin/` |

## 4.4 Class / course management (standalone — not ILIAS sync)

| Aspect | Detail |
|---|---|
| Purpose | Create class + join code; join/leave; enroll; sections |
| Access | Teachers create/manage; students join/leave |
| Tables | Department, Subject, Classroom, CourseSection, Enrollment |
| API | `/api/classes/...` |
| Frontend | `ClassesPage.jsx`, `ClassDetail.jsx` |

## 4.5 Assignment retrieval, listing, deadlines, submissions

| Aspect | Detail |
|---|---|
| Purpose | Publish work, list deadlines, submit PDF before deadline, grade |
| Access | Teachers create/manage; students submit/view own rows |
| Tables | Assignment*, StudentAssignment, Submission* |
| Key logic | `_fan_out`, `estimate_hours`, `mark_overdue`, PDF-only submit |
| API | `/api/assignments/teacher/`, `student/`, submit, grade, manage |
| Frontend | `AssignmentForm.jsx`, `AssignmentsPage.jsx`, `AssignmentDetail.jsx`, dashboards |

**Known inconsistency:** model field `Assignment.allow_late` defaults to `True`, but `SubmitAssignmentView` **always rejects** late uploads. Defend the **view behaviour** in viva.

## 4.6 Priority and time estimates

| Aspect | Detail |
|---|---|
| Purpose | Teacher-set or default priority; rule-based hour estimate (not ML) |
| Logic | `assignments/services.py` → `estimate_hours` |
| Storage | `StudentAssignment.priority`, `estimated_hours`, `student_adjusted_hours` |

## 4.7 Reminder scheduling and notifications

| Aspect | Detail |
|---|---|
| Purpose | Colour-coded urgency reminders; dedupe; optional email |
| Access | Students see own notifications; teachers/admins can run job |
| Tables | Notification, ReminderLog (+ StudentAssignment, Assignment) |
| Backend | `notifications/services.py`, `tasks.py`, `views.py`, `run_reminders` command |
| API | `/api/notifications/`, `read/`, `read-all/`, `run/` |
| Frontend | `Reminders.jsx` |

## 4.8 Dashboards

| Role | Frontend | Data source |
|---|---|---|
| Student | `StudentDashboard.jsx` | `GET /api/assignments/student/` |
| Teacher | `TeacherDashboard.jsx` | Teacher assignment / class APIs |

## 4.9 Analytics and reports

| Aspect | Detail |
|---|---|
| Purpose | Weekly/monthly stats and PDF download |
| Backend | `analytics/views.py`, `services.py`, `pdf.py` |
| API | `/api/analytics/`, `/api/analytics/pdf/` |
| Frontend | `Reports.jsx` |

## 4.10 Quizzes

| Aspect | Detail |
|---|---|
| Types | MCQ, true/false, short, essay |
| API | `/api/quizzes/...` |
| Frontend | `QuizForm.jsx`, `TakeQuiz.jsx`, `QuizResults.jsx` |
| Tables | Quiz, Question, Choice, QuizAttempt, AttemptAnswer |

## 4.11 Communication

| Aspect | Detail |
|---|---|
| Features | Announcements, forum topics/posts, direct messages |
| API | `/api/communication/...` |
| Frontend | Class detail tabs + `ForumTopicPage.jsx` |
| Tables | Announcement, Forum, ForumTopic, ForumPost, DirectMessage |

## 4.12 Course materials

| Aspect | Detail |
|---|---|
| Features | File/link materials, download tracking |
| API | `/api/content/...` |
| Tables | Material, MaterialDownload |

## 4.13 Gradebook

| Aspect | Detail |
|---|---|
| Features | Class grade overview + comments |
| API | `/api/gradebook/` |
| Tables | GradeComment (+ scores from submissions / quiz attempts) |

## 4.14 Settings and configuration

Environment **names** (values not listed here):  
`DJANGO_SECRET_KEY`, `DJANGO_DEBUG`, `DJANGO_ALLOWED_HOSTS`, `DATABASE_URL`, `REDIS_URL`, `CORS_ALLOWED_ORIGINS`, `FRONTEND_URL`, `EMAIL_BACKEND`, `EMAIL_HOST`, `EMAIL_PORT`, `EMAIL_USE_TLS`, `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD`, `DEFAULT_FROM_EMAIL`, `STUDENT_SHEET_ID`, `TEACHER_SHEET_ID`, `SHEET_CACHE_SECONDS`, `VITE_API_URL`.

## 4.15 Explicitly not implemented

- ILIAS / Moodle / Canvas connectors  
- SMS / mobile push  
- WebSocket real-time push  
- Machine-learning time estimates  
- Native mobile apps  

---

# 5. Frontend pages (route map)

From `frontend/src/App.jsx`:

| Route | Page | Typical role |
|---|---|---|
| `/login` | Login | Public |
| `/admin-login` | AdminLogin | Public |
| `/register` | Register | Public |
| `/forgot-password` | ForgotPassword | Public |
| `/reset-password` | ResetPassword | Public |
| `/student` | StudentDashboard | Student |
| `/teacher` | TeacherDashboard | Teacher |
| `/admin-panel` | AdminUsers | Admin |
| `/admin/departments` (+ `/:id`) | Admin departments | Admin |
| `/admin/subjects` (+ `/:id`) | Admin subjects | Admin |
| `/classes`, `/classes/:id` | Classes | Authenticated |
| `/assignments` (+ new/edit/detail) | Assignments | Role-gated |
| `/quizzes/...` | Quiz flows | Role-gated |
| `/forum/:id` | Forum topic | Authenticated |
| `/reminders` | Reminders | Authenticated |
| `/reports` | Reports | Authenticated |
| `/profile` | Profile | Authenticated |

---

# 6. API surface (high level)

Mounted in `backend/ars/urls.py`:

| Prefix | App |
|---|---|
| `/api/auth/` | accounts |
| `/api/classes/` | classrooms |
| `/api/departments/` | classrooms (department urls) |
| `/api/subjects/` | classrooms (subject urls) |
| `/api/assignments/` | assignments |
| `/api/notifications/` | notifications |
| `/api/analytics/` | analytics |
| `/api/quizzes/` | quizzes |
| `/api/communication/` | communication |
| `/api/content/` | content |
| `/api/gradebook/` | gradebook |
| `/admin/` | Django admin |

JWT: access lifetime **24 hours**, refresh **7 days** (`SIMPLE_JWT` in settings). Time zone: **Asia/Karachi**.

---

# 7. Viva preparation

## 7.1 One-sentence pitch (safe)

> ARS is a standalone React + Django class system that stores assignments locally, assigns per-student priority and rule-based hour estimates, and generates colour-coded, de-duplicated deadline reminders—optionally emailed—without depending on an external LMS.

## 7.2 Likely examiner questions

1. **How do you integrate with ILIAS?**  
   We do not. Scope is standalone. Registration uses Google Sheets CSV, not ILIAS SSO. Assignments live in our database.

2. **Where do assignments come from?**  
   The teacher creates them in ARS; fan-out creates one `StudentAssignment` per enrolment.

3. **How is reminder severity decided?**  
   Explain `compute_severity` windows and high-priority lift; cite `notifications/services.py`.

4. **How do you avoid duplicate reminders?**  
   `ReminderLog` unique on `(student_assignment, severity)`.

5. **What if Celery/Redis is down during the demo?**  
   Run `python manage.py run_reminders` or `POST /api/notifications/run/`.

6. **Why SQLite and PostgreSQL?**  
   SQLite for portable USB/local demo; Compose uses PostgreSQL 16 for multi-container deploy.

7. **Is the time estimate AI/ML?**  
   No—fixed rules in `estimate_hours` (teacher suggestion, or words + attachments + days).

8. **Security controls?**  
   Password hashing, JWT, role checks, login lockout, PDF-only submissions, CORS allowlist. Do not claim ILIAS SSO.

9. **Database design highlight?**  
   Separate master assignment from per-student state; ReminderLog enforces reminder integrity.

10. **Limitations?**  
    No LMS import; email needs SMTP config; reminder freshness depends on job interval; SQLite not for heavy concurrent campus load; `allow_late` not wired to submit view.

## 7.3 Demo script aligned with code

1. Login as demonstration teacher/student (do **not** re-run `seed_demo` on a prepared USB database).  
2. Show class join code / enrolment.  
3. Create or open an assignment; show student dashboard priority + countdown.  
4. Teacher: **Run reminder job** on the Reminders page.  
5. Student: coloured reminder card; mark read.  
6. Optional: PDF submit before deadline; show late submit rejection.

## 7.4 Files worth citing verbally

- Reminder core: `backend/notifications/services.py`  
- Estimate / overdue: `backend/assignments/services.py`  
- Fan-out create: `backend/assignments/views.py` (`_fan_out`)  
- Auth + lockout: `backend/accounts/views.py`  
- Sheet lookup: `backend/accounts/sheet_lookup.py`  
- Stack claim: `README.md`, `docs/fydp/Project_Allocation_Form.md`

---

# 8. Honest project title recommendation

Use the title that matches allocation and README:

**Assignment Reminder System (ARS)**

Avoid claiming “using ILIAS LMS” unless supervisors have a signed document that forces that wording **and** you explicitly clarify that ILIAS integration was **not implemented** and remains future work.

---

*End of audit document. Generated from existing source inspection only; no project code was modified to produce this file.*
