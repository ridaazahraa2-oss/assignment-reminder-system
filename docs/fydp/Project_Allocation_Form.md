:::cover
## University of Southern Punjab
Department of Computer Science
BS Computer Science
# Final Year Design Project
Project Allocation Form
Assignment Reminder System (ARS)
FYDP-I / FYDP-II
Date of this copy: 18 October 2026
:::

> Write the session, group member names, registration numbers, and supervisor name in the blank lines before this form is signed. Those details are not stored in the project repository.

# 1. Project identification

| Field | Entry |
|---|---|
| Project title | Assignment Reminder System (ARS) |
| Project type | Web application |
| Degree programme | BS Computer Science |
| Department | Computer Science, University of Southern Punjab |
| Phase | Allocated in FYDP-I; implemented and submitted in FYDP-II |
| Submission deadline | 19 October 2026 |
| Session | ______________________________ |
| Supervisor | ______________________________ |
| Co-supervisor (if any) | ______________________________ |

# 2. Group members

| No. | Name | Registration number | Signature |
|---|---|---|---|
| 1 | Aqsa Malik | | |
| 2 | Kashaf Ishfaq | | |
| 3 | Rida Zahra | | |

# 3. Abstract

Students miss assignment deadlines when work is scattered across chat groups, paper notices, and general learning sites that do not show how urgent each task is. The Assignment Reminder System is a focused web application for a teacher and the students of a class. The teacher creates a class, receives a join code, and publishes assignments, quizzes, announcements, and course materials. Each enrolled student receives a personal row for every assignment, with a priority, a rule-based time estimate, and a colour-coded reminder as the deadline approaches.

The system is not a plugin for Moodle or any other learning platform. It is a standalone application: a React interface, a Django REST API, and a relational database (SQLite on a single computer, PostgreSQL when Docker is used). Accounts are created from an official registration list. Five failed logins lock an account for fifteen minutes. Reminders can be produced by a scheduled job or, for a demonstration, by one management command.

# 4. Problem statement

Existing classroom tools store deadlines, but they treat every unfinished task in much the same way. A student with several subjects cannot see, in one place, which task is due within a day, which can wait, and how long the work is likely to take. Teachers also need a simple class boundary: one join code, one set of enrolled students, and one place to collect files before the deadline. ARS is allocated to close that gap for a university class without taking on the full scope of a campus learning-management system.

# 5. Objectives

1. Let a teacher create a class and let students join it with a code or by email enrolment.
2. Publish assignments to every enrolled student and accept file submissions only before the deadline.
3. Give each student a priority (high, medium, low) and a rule-based estimate of hours.
4. Generate in-app reminders whose severity depends on time left and on priority, without sending the same severity twice.
5. Mark unfinished work overdue after the deadline.
6. Support the class activities required alongside reminders: quizzes, a gradebook, announcements, a forum, messages, and course materials.
7. Restrict each action to the correct role: student, teacher, or administrator.
8. Keep the design portable: SQLite or PostgreSQL, and a documented way to run the project on Windows.

# 6. Scope agreed at allocation

**Inside the project**

- Registration and login for students and teachers, plus a separate administrator sign-in.
- Departments, subjects, classes, sections, and enrolments.
- Assignments, attachments, submissions, grades, and feedback.
- Priority, time estimates, colour-coded reminders, and overdue status.
- Quizzes (multiple choice, true/false, short answer, essay), a weighted gradebook, announcements, a class forum, direct messages, and course materials.
- Dashboards and weekly or monthly reports, including chart data and a downloadable report.
- A README that explains installation, dependencies, the database, and how to run the system.

**Outside the project**

- SMS and mobile push notifications.
- A live chat service beyond the stored direct messages.
- Connectors that import courses from Moodle or Canvas.
- Native mobile applications.
- Machine-learning estimates. The time estimate is a fixed set of rules so it can be explained in a viva.

# 7. Proposed tools

| Layer | Choice |
|---|---|
| Interface | React, Vite, Bootstrap |
| Server | Python, Django, Django REST Framework |
| Authentication | JSON Web Tokens (24-hour access token) |
| Database | SQLite locally; PostgreSQL in Docker |
| Optional jobs | Celery and Redis; a manual reminder command is always available |
| Documents and tests | ReportLab for PDF output; Django tests; a written test-case list |

# 8. Planned phases

| Phase | Work | Expected result |
|---|---|---|
| FYDP-I | Problem, allocation, SRS, and design of accounts, classes, assignments, and reminders | Approved requirements and design |
| FYDP-II early | Authentication, classes, assignments, estimates, reminders, dashboards | Working core that can be demonstrated |
| FYDP-II later | Quizzes, gradebook, communication, materials, administration, tests, and deployment notes | Complete system |
| Submission | Final report, SRS, this form, progress report, source code, database, README | USB and one ring-bound report, due 19 October 2026 |

# 9. Deliverables named in the allocation

1. Software Requirements Specification (FYDP-I SRS).
2. This Project Allocation Form.
3. Progress Report.
4. FYDP-II final report, printed and ring-bound, and a digital copy.
5. Source code required to run the project.
6. Project database produced by migrations and the demo seed command.
7. README with title, tools, system requirements, installation, dependencies, database setup, and run instructions.

# 10. Method

The group will not start from a Moodle plugin. The work is a separate web application, built in two passes that match the department's FYDP split.

FYDP-I records the problem, the users, and the rules that make ARS different from a plain deadline list: the join code, the personal assignment row, the hour estimate, and the colour-coded reminder. Those rules are written in the Software Requirements Specification so a later change can be checked against them.

FYDP-II builds the rules in Django and React, then adds the class tools needed to demonstrate a real course: quizzes, a weighted gradebook, announcements, a forum, course materials, and administration of departments and subjects. Each rule that can be checked without a browser is covered by an automated test. The demonstration path is written as a viva script so the examiner can follow it on the seeded database.

# 11. Why these tools

| Choice | Reason |
|---|---|
| React and Vite | The dashboards, class page, and quiz page are separate screens that share one signed-in layout. Vite serves them in development and builds them for Docker. |
| Django and Django REST Framework | Models, migrations, and JSON views stay in one project. The same models run on SQLite and on PostgreSQL. |
| JWT | The browser calls the API with a bearer token. The access token lasts 24 hours. |
| SQLite for the submitted copy | One file, `db.sqlite3`, is the complete database an examiner can copy. |
| PostgreSQL in Docker | The same code can run as a small server stack without a second design. |
| A reminder command besides Celery | The viva must run on a laboratory PC that may not have Redis. |
| ReportLab | Gradebook export, analytics PDF, and these submission documents are produced on the server or from the docs folder. |

# 12. Success criteria

The allocation is met when all of the following are true on the submitted source tree:

1. A teacher can create a class and a student can join it once with the code.
2. Publishing an assignment creates one row for each enrolled student.
3. The hour figure follows the written rule, and a high-priority task inside a week is raised by one reminder step.
4. A file uploaded after the deadline is rejected, and unfinished work is marked overdue.
5. A multiple-choice quiz receives an automatic score, and the gradebook can weight assignments and quizzes.
6. Five failed logins lock the account for 15 minutes, and a student cannot create an assignment.
7. `python manage.py test` completes without a failure. On 18 October 2026 that command ran 23 tests and reported OK.
8. The README explains installation, dependencies, the database, and how to run the project.

# 13. Risks accepted at allocation

| Risk | Effect | Response agreed |
|---|---|---|
| The official registration sheet is unreachable | Self-registration cannot look up a number | Administrators can still create accounts. The seed command supplies the viva users. |
| Redis is not installed in the lab | Celery does not run | `run_reminders` produces the same notifications. |
| SMTP password is not supplied | Reset mail and announcement mail do not leave the machine | In-app reminders and login do not depend on mail. |
| A full campus LMS is expected by name | The product would never finish | ARS stays a class tool. SMS, push, and Moodle connectors stay out of scope. |
| Late policy may be debated | Teachers sometimes want a penalty instead of a block | The submit path rejects late files. A flag exists on the assignment for a later change; this submission does not turn that flag on. |

# 14. Roles inside the group

The department form asks for a group. The names are filled on the cover. The work itself is shared across these responsibilities:

| Responsibility | Work |
|---|---|
| Requirements | SRS, this form, and the progress report |
| Server | Django apps, rules for estimates and reminders, tests |
| Interface | React screens, role guards, dashboards and charts |
| Data and handover | Migrations, seed data, README, database file, final report |

# 15. What the examiner receives

| Item | File |
|---|---|
| This form | Project Allocation Form |
| Requirements | FYDP-I SRS |
| Progress | Progress Report |
| Final report | FYDP-II Final Report, digital and one ring-bound print |
| Source | `backend`, `frontend`, `docs`, `docker-compose.yml` |
| Database | `db.sqlite3` after migrate and seed |
| Run instructions | `README.md`, sections 1 to 7 |

# 16. Approval

| Role | Name | Signature | Date |
|---|---|---|---|
| Group leader | | | |
| Supervisor | | | |
| FYDP coordinator | | | |

> Supervisor remarks:

________________________________________________________________

________________________________________________________________

________________________________________________________________
