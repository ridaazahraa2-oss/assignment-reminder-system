:::cover
## University of Southern Punjab
Department of Computer Science
BS Computer Science
# Final Year Design Project
Progress Report
Assignment Reminder System (ARS)
Report date: 18 October 2026
FYDP-II submission deadline: 19 October 2026
:::

> Write the session, group member names, registration numbers, and supervisor name in the blank lines before this report is signed.

# 1. Project identification

| Field | Entry |
|---|---|
| Title | Assignment Reminder System (ARS) |
| Programme | BS Computer Science |
| Department | Computer Science, University of Southern Punjab |
| Session | ______________________________ |
| Supervisor | ______________________________ |
| Reporting date | 18 October 2026 |
| Overall status | Implementation complete. Submission pack is being assembled. |

| No. | Name | Registration number |
|---|---|---|
| 1 | Aqsa Malik | |
| 2 | Kashaf Ishfaq | |
| 3 | Rida Zahra | |

# 2. Purpose of this report

This report tells the supervisor what has been finished in ARS, what was verified, and what remains before the FYDP-II deadline of 19 October 2026. It covers both the original reminder system and the class features added so that a teacher can run a course in the same application.

# 3. Work completed

## 3.1 Requirements and design

The requirements baseline is written as an IEEE-style Software Requirements Specification. It records users, functional requirements FR-01 to FR-18, the reminder rules, the time-estimate rules, security rules, and the data stored by the system. The design is a browser interface, a REST API, and a relational database. Roles are student, teacher, and administrator. The product is a separate web application, not a Moodle plugin.

## 3.2 Accounts and access

- A person registers only when the registration number is found on the official student or teacher list.
- Login returns a JWT access token (24 hours) and a refresh token (7 days).
- Five failed logins lock the account for 15 minutes.
- Students and teachers cannot use the administrator sign-in page.
- An administrator can create users, change roles, and grant extra rights: manage users, manage all classes, and view reports. The last administrator cannot be removed from that role.
- Password reset mail is sent only when an SMTP password is configured. Without it, the rest of the system still runs.

## 3.3 Classes, assignments, and the ARS rules

- Administrators maintain departments and subjects. Each receives a numeric code.
- A teacher creates a class against a subject. The class gets a 6-character join code. Students join with the code or are enrolled by email.
- Publishing an assignment creates one student row for every enrolled student.
- The student sets priority to high, medium, or low.
- The hour estimate uses the teacher's suggested hours when those are provided. Otherwise it uses description length, number of attachments, and days until the deadline, with a minimum of 1.0 hour. The student may adjust the figure.
- A student uploads one or more files before the deadline. After the deadline the API rejects the upload.
- Unfinished work past the deadline is marked overdue.
- Reminders use three windows: high within 24 hours, medium within 3 days, and low within 7 days. High priority raises the severity by one step inside those windows. The same severity is not created twice for the same student assignment. A management command runs the job immediately for a demonstration. Celery can repeat it every 15 minutes when Redis is available.

## 3.4 Course features added in FYDP-II

- Quizzes with multiple choice, true/false, short answer, and essay questions. A time limit auto-submits the attempt. Multiple choice and true/false are marked automatically. Short answers and essays are marked by the teacher.
- Gradebook with a class weight (default 60 percent assignments and 40 percent quizzes), comments, and CSV or PDF export.
- Announcements, a forum for each class, and direct messages.
- Course materials as files or links, grouped in weekly or topic sections, with a download count.
- Student and teacher dashboards, reminder list, and weekly or monthly analytics.

## 3.5 Quality and handover documents

- Django tests cover registration and login, lockout, the rule that a student cannot create an assignment, join codes, fan-out of student rows, the time estimate, overdue marking, reminder windows, and reminder de-duplication.
- A written test plan, a test-case catalogue, a user manual, a viva script, and deployment notes are in the `docs` folder.
- The project README states the title, tools, system requirements, installation, dependencies, database setup, and the steps to run the system, as required for the USB.

# 4. Progress against objectives

| Objective | Status | Evidence |
|---|---|---|
| Class with join code and enrolment | Complete | `classrooms` app; class screens |
| Assignments and on-time file submission | Complete | `assignments` app; late upload returns an error |
| Priority and rule-based time estimate | Complete | `estimate_hours` in `assignments/services.py` |
| Colour-coded reminders and overdue status | Complete | `notifications/services.py`; Reminders screen |
| Quizzes, gradebook, messages, materials | Complete | `quizzes`, `gradebook`, `communication`, `content` |
| Role separation and lockout | Complete | Account tests and route guards |
| Portable database and run instructions | Complete | SQLite default, PostgreSQL in Docker, README |
| Printed report and signed forms | In progress | Report PDF is prepared; names and signatures are still blank |

The implementation objectives are complete. The remaining work is administrative: fill in group and supervisor details, sign the forms, print and bind the final report, and copy the USB contents.

# 5. Difficulties and how they were handled

| Difficulty | What was done |
|---|---|
| A full learning platform was too large for the time available | ARS keeps Moodle-like class tools that the course needs, and leaves out SMS, push notifications, live chat services, and Moodle or Canvas connectors. |
| A learned time estimate cannot be defended easily in a viva | The estimate is a documented rule: teacher hours if given, otherwise words, attachments, and days left. |
| Scheduled jobs need Redis, which may not be running in a lab | `python manage.py run_reminders` produces reminders without Celery. |
| Password-reset email needs an external SMTP key | Mail is optional. Login, classes, and reminders do not depend on it. |
| Two databases were requested by the design (simple lab setup and a server setup) | SQLite is the default file `backend/db.sqlite3`. Docker Compose uses PostgreSQL 16 with the same Django models. |

# 6. Demonstration data

After `python manage.py migrate` and `python manage.py seed_demo`, the database contains an administrator, a teacher, a student, departments, a subject, a class, an assignment due in about 20 hours, a quiz, an announcement, and a course material.

| Role | Email | Password |
|---|---|---|
| Administrator | admin@ars.edu | Admin123! |
| Teacher | teacher@ars.edu | Teacher123! |
| Student | student@ars.edu | Student123! |

The administrator signs in at `/admin-login`. The teacher and the student use the main sign-in page.

# 7. Work remaining before 19 October 2026

1. Enter the legal names, registration numbers, session, and supervisor on the allocation form, this progress report, the SRS cover, and the final report cover.
2. Obtain the supervisor's signature.
3. Print one ring-bound copy of the FYDP-II final report.
4. Copy onto the USB: the report PDF, the source code, `backend/db.sqlite3`, and `README.md`.
5. Confirm that FYDP-I eligibility items already accepted by the department (SRS, allocation form, and this progress report) are the copies the supervisor expects.

# 8. Record of the automated tests

On 18 October 2026 the command `python manage.py test` was run in `backend` with the project virtual environment. Django created a temporary test database, ran 23 tests in about 24 seconds, reported OK, and destroyed the test database. The system check reported no issues. The tests, and what each one locks in, are:

| Test | What it confirms |
|---|---|
| test_parses_student_and_teacher_headers | The registration sheet reader accepts the expected column names |
| test_register_and_login | A listed student can register and receive a token |
| test_register_teacher_from_sheet | A listed teacher registers with the teacher role |
| test_unknown_registration_number | An unknown number is rejected |
| test_duplicate_registration | The same registration cannot be used twice |
| test_lockout_after_five_failures | The fifth bad password locks the account |
| test_student_cannot_create_assignment | A student who calls the teacher endpoint is refused |
| test_join_code_enrolls_student | A valid code creates one enrolment |
| test_create_fans_out_and_estimates_time | One student row is created per enrolment, with an estimate |
| test_overdue_marking | Work left unfinished after the deadline becomes overdue |
| test_severity_windows | 24 hours, 3 days, and 7 days map to high, medium, and low |
| test_reminder_generation_dedupes | A second reminder run adds no duplicate |
| test_estimate_uses_teacher_hours | A teacher-entered duration overrides the word count |
| test_cannot_self_register_as_admin | Public registration cannot create an administrator |
| test_student_cannot_list_users | A student cannot open the user list |
| test_admin_can_list_users_and_grant_rights | An administrator can list users and set extra rights |
| test_cannot_demote_last_admin | The last administrator cannot be removed |
| test_department_crud_and_class_link | Departments can be maintained and a class keeps the link |
| test_submit_and_reject_late | An on-time upload is stored; a late upload is rejected |
| test_mcq_autograde | A multiple-choice answer is marked from the correct choice |
| test_announcement_notifies | An announcement creates a notification for the class |
| test_gradebook_weights | The weighted final uses the class assignment and quiz weights |
| test_material_download_increments | A download increases the material's download count |

The written catalogue in `docs/TEST_CASES.md` adds manual cases for the same areas: authentication, users, departments, subjects, classes, assignments, quizzes and the gradebook, reminders, reports, profile, and security. Those cases are the script for a tester who is clicking through the browser. They are not a second automated run.

# 9. What is in the seeded database

`python manage.py seed_demo` was applied to `backend/db.sqlite3`. A direct count of that file on 18 October 2026 showed 36 application tables. The rows an examiner will actually see include:

| Table | Rows |
|---|---|
| Users | 5 |
| Departments | 6 |
| Subjects | 7 |
| Classes | 5 |
| Enrolments | 5 |
| Course sections | 4 |
| Assignments | 2 |
| Student assignment rows | 3 |
| Submissions | 2 |
| Quizzes | 3 |
| Questions | 5 |
| Quiz attempts | 2 |
| Announcements | 1 |
| Forum topics | 1 |
| Materials | 1 |
| Notifications | 2 |

Empty tables are expected. Nobody has sent a direct message, nobody has written a grade comment, and the Django session table is unused because the API uses tokens. Those empty tables are created by migrations. They are not missing files.

The interface title in the sidebar is Assignify. The product name in the report, the README, and the database seed is Assignment Reminder System (ARS).

# 10. Screens finished

| Screen | Route | Status |
|---|---|---|
| Login, register, forgot password, reset password | `/login`, `/register`, `/forgot-password`, `/reset-password` | Complete |
| Administrator login | `/admin-login` | Complete |
| Student dashboard | `/student` | Complete |
| Teacher dashboard | `/teacher` | Complete |
| Users, departments, subjects | `/admin-panel`, `/admin/departments`, `/admin/subjects` | Complete |
| Classes and class detail | `/classes`, `/classes/:id` | Complete |
| Assignments, create, edit, detail | `/assignments` and the teacher and student detail routes | Complete |
| Quiz create, take, results | `/quizzes/new`, `/quizzes/:id/take`, `/quizzes/:id/results` | Complete |
| Forum topic | `/forum/:id` | Complete |
| Reminders and reports | `/reminders`, `/reports` | Complete |
| Profile | `/profile` | Complete |

Direct messages have an API at `/api/communication/messages/`. The sidebar does not contain a Messages item. Announcements and the class forum are the communication screens used in the viva.

# 11. Handover check

| Check | Result on 18 October 2026 |
|---|---|
| Backend Python files compile | Pass |
| Django system check | No issues |
| Automated tests | 23 passed |
| Final report PDF | Text extracts from every page; abstract, declaration, references, and the worked estimate 5.5 are present |
| SRS PDF | FR-01 through FR-18 are present |
| Allocation form PDF | Title, objectives, and approval block are present |
| Progress report PDF | Work completed and declaration are present |
| README sections 1 to 7 | Present at the project root and in the USB folder |
| Database file | `db.sqlite3`, about 508 KB, opens as SQLite and returns the row counts above |
| Source required to run | `manage.py`, `requirements.txt`, `frontend/package.json`, `frontend/src/App.jsx`, `docker-compose.yml`, `.env.example` |

Package markers named `__init__.py` inside Django apps are allowed to contain only a short comment. A migration package needs that file even when it holds no extra code. They are not unfinished documents.

# 12. Declaration

We state that the work described above is the Assignment Reminder System submitted as our Final Year Design Project, and that the status column reflects the system in the project folder on 18 October 2026.

| Role | Name | Signature | Date |
|---|---|---|---|
| Student | | | |
| Student | | | |
| Student | | | |
| Supervisor | | | |

> Supervisor comments:

________________________________________________________________

________________________________________________________________

________________________________________________________________
