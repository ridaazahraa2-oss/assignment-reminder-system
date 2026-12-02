:::cover
## University of Southern Punjab
Department of Computer Science
BS Computer Science
# Software Requirements Specification
Assignment Reminder System (ARS)
FYDP-I requirements baseline, including the FYDP-II extensions that were built
Document date: 18 October 2026
Prepared for the FYDP-II submission of 19 October 2026
:::

> Write the session, group member names, registration numbers, and supervisor name below before submission. This SRS is the requirements baseline for the system that was implemented. It includes the FYDP-I core (accounts, classes, assignments, estimates, and reminders) and the FYDP-II extensions (quizzes, gradebook, communication, materials, and administration) so the baseline matches the product under examination.

| Field | Entry |
|---|---|
| Project | Assignment Reminder System (ARS) |
| Session | ______________________________ |
| Supervisor | ______________________________ |
| Group members | Aqsa Malik; Kashaf Ishfaq; Rida Zahra |

# 1. Introduction

## 1.1 Purpose

This Software Requirements Specification (SRS) describes what the Assignment Reminder System shall do. It is written for the project supervisor, the examiners, and the developers. The structure follows the usual sections of IEEE Std 830: introduction, overall description, and specific requirements. Where this document names a rule, the implementation in the Django project is expected to follow that rule.

## 1.2 Scope

ARS is a web application for one university department's classes. A teacher owns a class. Students join that class. The teacher publishes work. Each student sees a personal list with priority, an estimated number of hours, a status, and colour-coded reminders as the deadline nears.

The product name is Assignment Reminder System, abbreviated ARS. The software shall:

- authenticate students, teachers, and administrators;
- manage departments, subjects, classes, and enrolments;
- publish assignments and collect files before the deadline;
- estimate effort with an explainable rule and let the student set priority;
- create reminder records and mark overdue work;
- run quizzes, compute a weighted grade, and show reports;
- carry announcements, a class forum, direct messages, and course materials.

The following are out of scope: SMS, mobile push, a Moodle or Canvas connector, native mobile apps, and a machine-learning estimate.

## 1.3 Definitions, acronyms, and abbreviations

| Term | Meaning |
|---|---|
| ARS | Assignment Reminder System |
| API | Application programming interface served by Django REST Framework |
| Class | A Classroom taught by one teacher, with one subject and one join code |
| Enrolment | The link that places a student inside a class |
| Student assignment | The personal row created for one student when an assignment is published |
| JWT | JSON Web Token used as the API credential |
| Priority | High, medium, or low, chosen by the student |
| Severity | Reminder level: low, medium, high, or overdue |
| SRS | This Software Requirements Specification |
| FYDP | Final Year Design Project |

## 1.4 References

1. IEEE Std 830-1998, IEEE Recommended Practice for Software Requirements Specifications.
2. IETF RFC 7519, JSON Web Token (JWT), May 2015.
3. Django Software Foundation, Django documentation, https://docs.djangoproject.com/.
4. Django REST Framework documentation, https://www.django-rest-framework.org/.
5. Meta Open Source, React documentation, https://react.dev/.
6. Moodle documentation, https://docs.moodle.org/, used only as a comparison of classroom features, not as a host platform.

## 1.5 Overview

Section 2 describes users, the environment, constraints, and assumptions. Section 3 lists the functional and non-functional requirements, the external interfaces, and the data the system stores. Section 4 records the main use cases.

# 2. Overall description

## 2.1 Product perspective

ARS is a new system. It is not a module inside Moodle, Google Classroom, or Canvas. Users reach it through a browser. The browser talks only to the ARS API. The API reads and writes a relational database. Files (submission uploads, assignment attachments, avatars, and course materials) are stored on the server file system under the media directory.

An optional worker (Celery with Redis) may generate reminders, mark overdue rows, and run a daily backup. The same reminder and overdue actions are available as Django management commands so a laboratory machine can demonstrate the system without Redis.

Registration of students and teachers depends on an external official list, read as a Google Sheet. If that list cannot be reached, lookup fails and self-registration does not proceed. Administrators can still create accounts directly.

## 2.2 Product functions

1. Account lookup, registration, login, logout, profile update, and password reset.
2. Department, subject, and user administration.
3. Class creation, join-by-code, enrol-by-email, archive, and weekly or topic sections.
4. Assignment publishing, editing, deletion with a change log, file submission, and grading.
5. Priority, time estimate, reminders, and overdue status.
6. Quizzes and attempts, with automatic marking of objective questions.
7. Weighted gradebook with export.
8. Announcements, forum topics and posts, and direct messages.
9. Course materials and download counts.
10. Dashboards and periodic reports.

## 2.3 User classes and characteristics

| User | Characteristics | Main rights |
|---|---|---|
| Student | Enrolled on one or more classes. Uses a personal dashboard. | Join a class, set priority, submit files on time, take a published quiz, read materials, use the forum and messages. |
| Teacher | Owns classes. | Create classes and work, enrol students, grade submissions and subjective quiz answers, post announcements, export the gradebook. |
| Administrator | Staff user. Signs in on a separate page. | Manage users, departments, and subjects. Always holds manage-users, all-classes, and reports rights. |

A teacher or another account may be granted extra rights by an administrator: manage users, manage all classes, or view reports. Signup shall not create an administrator.

## 2.4 Operating environment

- Client: a current Chrome, Edge, or Firefox. The layout shall remain usable when the window is narrowed to phone width; the sidebar stacks.
- Server: Python 3.12 and Django 5. The development server is acceptable for the viva. Gunicorn is used in Docker.
- Interface build: Node.js 22 and Vite.
- Database: SQLite 3 as a single file, or PostgreSQL 16.
- Clock: the application time zone is Asia/Karachi.
- Optional: Redis 7 and a Celery worker.

## 2.5 Constraints

- Passwords shall be stored only as hashes.
- API calls other than lookup, registration, login, and password reset shall require a valid access token.
- A student shall not create or delete assignments.
- A file submission after the deadline shall be rejected.
- Each attachment is limited to 10 MB. A request body is limited to 55 MB. A submission allows up to five files.
- Department codes and subject codes shall be numeric.
- The time estimate shall be computed by the rule in FR-06, not by a trained model.
- The group shall be able to run the viva path without paid SMS or push services.

## 2.6 Assumptions and dependencies

- The department can provide, or already holds, the official registration sheet used at signup.
- Browsers allow the interface origin configured in CORS (by default the Vite origin on port 5173).
- Email delivery is a dependency only for password reset and for announcement mail. It is not a dependency for reminders shown inside the application.
- Demo accounts created by the seed command are for examination, not for a production campus rollout.

# 3. Specific requirements

## 3.1 External interface requirements

### 3.1.1 User interface

The interface shall provide separate entry screens for ordinary login, administrator login, registration, forgotten password, and password reset. After login, the home page shall depend on the role: student dashboard, teacher dashboard, or user administration.

Colour shall communicate reminder severity: high (due within 24 hours, or escalated), medium, low, and overdue. Priority shall be visible on the student assignment. The student dashboard shall show a countdown to the deadline.

### 3.1.2 Software interfaces

The browser shall call the API under the prefix `/api`. The groups are:

| Area | Prefix |
|---|---|
| Authentication | `/api/auth/` |
| Classes | `/api/classes/` |
| Assignments | `/api/assignments/` |
| Notifications | `/api/notifications/` |
| Analytics | `/api/analytics/` |

Media files shall be served from `/media/`. The Vite development server shall proxy `/api` and `/media` to the Django process on port 8000.

### 3.1.3 Communications interfaces

- Authentication header: `Authorization: Bearer <access token>`.
- Access token lifetime: 24 hours. Refresh token lifetime: 7 days.
- When email is configured, the server shall send mail through SMTP (port 587, TLS). When it is not configured, in-app behaviour shall continue and mail shall be skipped.

## 3.2 Functional requirements

### FR-01 Registration and login

The system shall look up a registration number on the student list and then the teacher list. A known number shall return the person's name, email, role, and registration number. An unknown number shall be rejected. An empty number shall be rejected with the message that a registration number is required.

Registration shall accept that official identity and a password chosen by the user. The role shall be the role from the list. A second registration with the same email, ignoring letter case, shall be rejected. Successful registration and successful login shall return an access token and a refresh token.

### FR-02 Role restrictions

A student shall not create, edit, or delete an assignment. A student shall not open the administrator home. A teacher shall not be accepted on the administrator login screen. Creating an administrator shall be possible only for an account that already has the right to manage users.

### FR-03 Assignment fan-out

When a teacher publishes an assignment in a class, the system shall create exactly one student-assignment row for each student enrolled in that class at that time. The default priority shall be medium. The default status shall be assigned.

### FR-04 Class membership

A teacher shall create a class by choosing a department and a subject in that department. The system shall store a unique join code of six characters drawn from uppercase letters and digits. A student who submits a valid code shall be enrolled once. Submitting the same code again shall not create a second enrolment. A teacher shall also be able to enrol a student by email.

### FR-05 Priority and status

The student who owns a row shall be able to set priority to high, medium, or low, and shall be able to move status among assigned, in progress, submitted, and completed, except where submission and overdue rules set the status themselves. Another student shall not change that row.

### FR-06 Time estimate

If the teacher has entered a suggested number of hours, the estimate shall be that number, and it shall not be below 0.5 hours. Otherwise the estimate shall be computed as:

hours = (word count of the description / 150) + (number of attachments x 0.5) + (days until the deadline, clamped between 1 and 7, x 0.5)

The result shall be rounded to one decimal place and shall not be below 1.0 hour. The student may store a separate adjusted figure. The figure shown as the effective estimate shall be the adjusted figure when it exists, and the system estimate otherwise.

### FR-07 Submission

A student shall submit by uploading at least one file against that student's own assignment row. If the current time is after the deadline, the system shall reject the upload and shall not create a submission. The implemented rule is that late submissions are not allowed, even though the assignment record has an allow-late flag for later policy changes. On success the row status shall become submitted.

### FR-08 Reminders

For an unfinished row whose deadline is still in the future, severity shall be:

| Hours remaining | Base severity |
|---|---|
| 24 or fewer | High |
| More than 24 and up to 72 | Medium |
| More than 72 and up to 168 | Low |
| More than 168 | No reminder |

If the priority is high, low shall be raised to medium, and medium shall be raised to high. High stays high. The system shall not insert a second reminder log for the same student assignment and the same severity. Completed and submitted rows shall not receive a new reminder.

### FR-09 Overdue work

When the deadline has passed and the status is not submitted and not completed, the status shall become overdue. An overdue reminder shall be recorded once for that row.

### FR-10 Quizzes

A teacher shall create a quiz with instructions, an optional section, a time limit in minutes, and questions of type multiple choice, true/false, short answer, or essay. A student shall have one attempt. When the time limit ends, the attempt shall be submitted. Multiple choice and true/false shall be marked from the stored correct choice. Short-answer and essay scores shall remain for the teacher to award. The teacher shall be able to open the results.

### FR-11 Communication

A teacher shall post an announcement on a class. The system shall notify enrolled students and, when email is configured and the user has email notifications enabled, send mail. Each class shall have one forum. Members of the class shall open topics and add posts. Any two users shall be able to exchange direct messages stored on the server. A message shall have a read flag.

### FR-12 Course content

A teacher shall attach a file or a link to a class, optionally under a section, with a display order. When a user downloads a file material, the system shall increment the download count and store who downloaded it and when.

### FR-13 Gradebook

For each enrolled student the system shall average the percentage scores of graded assignment submissions and the percentage scores of submitted quizzes. The class weight shall default to 60 for assignments and 40 for quizzes. The final figure shall be the weighted average of the parts that exist. If a student has no graded assignments, that part shall be omitted rather than treated as zero. The teacher shall export the sheet as CSV or as PDF and shall be able to store a comment per student.

### FR-14 Administration

An administrator shall create, edit, and deactivate departments and subjects. A department code shall be numeric and unique. A subject shall belong to one department, and the pair of department and subject name shall be unique. Opening a department or a subject shall list the classes linked to it. An administrator shall list users, change roles, and set the extra rights named in section 2.3. The system shall refuse a change that would leave no administrator.

### FR-15 Reports

A student shall see personal counts: total, completed, overdue, in progress, assigned, quizzes taken, and completion rate, for a weekly window (7 days) or a monthly window (30 days), plus a daily trend. A teacher shall see the same kind of summary for assignments that teacher created. An account allowed to manage all classes shall see all rows. The interface shall show these figures on charts. A report PDF shall be downloadable from the reports screen.

### FR-16 Profile

A signed-in user shall view and update the display name, the password, and the email-notification switch. The email address used as the login name shall remain the account identity.

### FR-17 Lockout

On each failed login the system shall increment a failure count. At five failures the account shall be locked for 15 minutes and further attempts during the lock shall be rejected. A successful login shall clear the failure count.

### FR-18 Password reset

A user who requests a reset shall receive an email only when SMTP is configured. The reset screen shall set a new password when the token is valid. An invalid or expired token shall not change the password.

## 3.3 Performance requirements

The viva path (login, open a class, open an assignment, run the reminder command, open the reminder list) shall complete on a laboratory laptop without a separate application server farm. List endpoints shall be paginated, with a page size of 50. Reminder generation shall skip rows that already have a log for the computed severity, so a second run in the same window adds no duplicate notifications.

## 3.4 Security requirements

| ID | Requirement |
|---|---|
| NFR-01 | Passwords shall be hashed by Django's password hasher. They shall never be returned by the API. |
| NFR-02 | Protected API operations shall require a valid JWT. |
| NFR-03 | A production deployment shall be served over HTTPS. The Docker and host notes describe that placement. |
| NFR-04 | CORS shall allow only the configured interface origins. |
| NFR-05 | Uploaded files shall be stored outside the source templates, under the media root, and shall respect the size limits in section 2.5. |
| NFR-06 | The secret key and the email password shall live in the environment file, which is not part of the source submitted as a template. The submitted template is `.env.example`. |
| NFR-07 | Administrator login shall be a separate screen and shall reject student and teacher accounts. |

## 3.5 Data requirements

The system shall persist at least the following:

| Store | Main facts |
|---|---|
| User | Email, name, role, registration number, password hash, lockout fields, notification preference, extra rights |
| Department and Subject | Name, numeric code, description, active flag; subject belongs to a department |
| Classroom | Name, subject, department, category, join code, teacher, dates, assignment weight, quiz weight, archived flag |
| Enrolment | Student, class, time of joining; one row per student per class |
| Course section | Class, title, week or topic label, order |
| Assignment | Class, title, description, deadline, teacher-suggested hours, max score, creator |
| Student assignment | Assignment, student, priority, status, estimated hours, adjusted hours |
| Submission and files | Time, grade, feedback, grader, original file name, size |
| Notification and reminder log | User, assignment, title, message, severity, channel, read flag; log unique on student assignment plus severity |
| Quiz, question, choice, attempt, answer | As named in FR-10; one attempt per student per quiz |
| Announcement, forum, topic, post, direct message | As named in FR-11 |
| Material and download | File or URL, order, download count, downloader, time |
| Grade comment | One comment per student per class |

Deleting a class shall remove its enrolments, sections, assignments, and related quiz and communication rows that are defined to cascade. A department or subject that is still referenced by a class shall not be removed out from under that class (the database uses protect).

The demonstration database is created by applying migrations and then the `seed_demo` command. That file is `backend/db.sqlite3`. There is no separate external dataset.

# 4. Use cases

## UC-01 Register

**Actor:** prospective student or teacher. **Precondition:** the registration number is on the official list and no account exists for that email. **Main flow:** the user enters the number, the system shows the official name and role, the user sets a password, the system stores the account and returns tokens. **Exception:** unknown number, or email already registered.

## UC-02 Sign in

**Actor:** student, teacher, or administrator. **Main flow:** the user submits email and password and receives tokens. The interface opens the home page for that role. **Exception:** wrong password increments the failure count; the fifth failure locks the account for 15 minutes.

## UC-03 Open a class

**Actor:** teacher. **Main flow:** the teacher selects a department and a subject, names the class, and saves. The system assigns a join code. The teacher copies the code for the students.

## UC-04 Join a class

**Actor:** student. **Main flow:** the student enters the code and becomes enrolled once.

## UC-05 Publish an assignment

**Actor:** teacher. **Precondition:** the teacher owns the class or has the right to manage all classes. **Main flow:** the teacher enters a title, a description, a deadline, and optional hours and files. The system creates one student row per enrolment and writes a change-log entry.

## UC-06 Submit work

**Actor:** student. **Precondition:** the deadline has not passed. **Main flow:** the student uploads files. The status becomes submitted. **Exception:** no file, or the deadline has passed.

## UC-07 Remind

**Actor:** system, started by the schedule or by a teacher running the reminder command during the viva. **Main flow:** overdue rows are marked; each remaining open row receives at most one new notification for its current severity.

## UC-08 Take a quiz

**Actor:** student. **Main flow:** the student starts the single attempt, answers, and submits, or the timer submits the attempt. Objective questions receive an automatic score.

## UC-09 Read the gradebook

**Actor:** teacher. **Main flow:** the teacher opens the class grades, sees assignment percentage, quiz percentage, and the weighted final, and exports CSV or PDF.

# 5. Screen requirements

Each route below is a required screen. The interface title in the sidebar may read Assignify. The product name remains Assignment Reminder System.

| Screen | Route | The screen shall |
|---|---|---|
| Ordinary sign-in | /login | Accept email and password and open the home page for that role |
| Administrator sign-in | /admin-login | Accept only an administrator |
| Registration | /register | Look up the registration number before the account is created |
| Forgotten password | /forgot-password | Accept an email and follow FR-18 |
| Reset password | /reset-password | Set a new password only when the token is valid |
| Student home | /student | List that student's rows with priority, estimate, status, and a countdown |
| Teacher home | /teacher | Summarise the teacher's workload |
| User administration | /admin-panel | List users and edit role and extra rights |
| Departments | /admin/departments and /admin/departments/:id | Create and edit departments and list their classes |
| Subjects | /admin/subjects and /admin/subjects/:id | Create and edit subjects inside a department |
| Classes | /classes and /classes/:id | Create, join, and open a class, including sections, materials, work, and grades |
| Assignment list | /assignments | Show the signed-in user's assignments |
| Create and edit assignment | /assignments/new and /assignments/:id/edit | Teachers only |
| Teacher assignment | /assignments/teacher/:id | Show submissions and grading |
| Student assignment | /assignments/:id | Show priority, estimate, and the upload control |
| Create quiz | /quizzes/new | Teachers only |
| Take quiz | /quizzes/:id/take | One attempt, with the time limit |
| Quiz results | /quizzes/:id/results | Show automatic scores and accept teacher marks for short and essay answers |
| Forum topic | /forum/:id | Show the topic and its posts |
| Reminders | /reminders | List notifications by severity and allow the reminder job to be run |
| Reports | /reports | Show weekly or monthly charts and offer a PDF |
| Profile | /profile | Edit name, password, and the email-notification switch |

The sidebar shall not be required to contain a separate Messages item. Direct messages remain an API, described in section 6.

# 6. API requirements

Protected operations shall require `Authorization: Bearer <access token>`. The groups below are the required surface. A missing token on a protected call shall receive HTTP 401. A call by the wrong role shall receive HTTP 403.

| Group | Operations the system shall provide |
|---|---|
| /api/auth/ | lookup, register, login, token refresh, me, change password, forgot password, reset password, directory, user list and user detail |
| /api/classes/ | list and create classes, join, class detail, leave, enrol by email, sections |
| Departments and subjects | list, create, and detail, mounted with the class routes under the classes application |
| /api/assignments/ | teacher list and detail, student list and detail, submit, grade, delete attachment |
| /api/notifications/ | list, mark one read, mark all read, run the reminder job |
| /api/analytics/ | JSON summary and a PDF |
| /api/quizzes/ | list and create, detail, start, submit, results, grade an attempt |
| /api/communication/ | announcements, forum topics, topic detail, messages |
| /api/content/ | list and create materials, delete, download |
| /api/gradebook/ | the weighted sheet for a class |

# 7. Field catalogue

| Record | Required fields |
|---|---|
| User | email unique, name, role, registration number unique when set, password hash, failed login count, locked until, email notifications, perm_manage_users, perm_manage_all_classes, perm_view_reports, is_active, is_staff, date_joined |
| Department | name unique, numeric code unique, description, is_active |
| Subject | name, numeric code unique, description, department, is_active; department plus name unique |
| Classroom | name, subject, department, category, join code unique, teacher, start date, end date, assignment weight default 60, quiz weight default 40, is_archived |
| Course section | classroom, title, week or topic, order |
| Enrollment | student, classroom, joined at; one row per pair |
| Assignment | classroom, title, description, deadline, teacher suggested hours, max score default 100, allow_late stored but not honoured by submit, created by |
| Assignment attachment | file, original name, size |
| Assignment change log | title, changed by, change type created or updated or deleted, details |
| Student assignment | assignment, student, priority, status, estimated hours, student adjusted hours |
| Submission | student assignment, submitted at, is_late, grade, feedback, graded by, graded at |
| Submission file | file, original name, size |
| Notification | user, assignment optional, title, message, severity, channel, is_read |
| Reminder log | student assignment, severity; the pair unique |
| Quiz | classroom, section optional, title, instructions, start, end, time limit minutes default 20, max score, published, created by |
| Question | quiz, type, prompt, points, order |
| Choice | question, text, is_correct |
| Quiz attempt | quiz, student unique together, started at, submitted at, auto score, score |
| Attempt answer | attempt, question unique together, choice or text, is_correct, awarded points |
| Announcement | classroom, author, title, body |
| Forum | one per classroom, title |
| Forum topic and post | forum, author, title; topic, author, body |
| Direct message | sender, recipient, body, is_read |
| Material | classroom, section optional, title, kind file or link, file or url, order, download count |
| Material download | material, user, downloaded at |
| Grade comment | classroom, student unique together, comment |

# 8. Acceptance detail

A requirement is accepted for this submission only when the behaviour in section 3 is the behaviour of the source. The mapping used on 18 October 2026 is:

| Requirement | Automated test that exercises it |
|---|---|
| FR-01 | test_register_and_login, test_register_teacher_from_sheet, test_unknown_registration_number |
| FR-02 | test_student_cannot_create_assignment, test_cannot_self_register_as_admin, test_student_cannot_list_users |
| FR-03 and FR-06 | test_create_fans_out_and_estimates_time, test_estimate_uses_teacher_hours |
| FR-04 | test_join_code_enrolls_student |
| FR-07 | test_submit_and_reject_late |
| FR-08 | test_severity_windows, test_reminder_generation_dedupes |
| FR-09 | test_overdue_marking |
| FR-10 | test_mcq_autograde |
| FR-11 | test_announcement_notifies |
| FR-12 | test_material_download_increments |
| FR-13 | test_gradebook_weights |
| FR-14 | test_admin_can_list_users_and_grant_rights, test_cannot_demote_last_admin, test_department_crud_and_class_link |
| FR-17 | test_lockout_after_five_failures |

FR-05, FR-15, FR-16, and FR-18 are checked from the written test-case catalogue and from the running screens. On that date `python manage.py test` ran 23 tests and reported OK.

# 9. Acceptance

The requirements FR-01, FR-02, FR-03, FR-06, FR-08, FR-09, and NFR lockout are covered by automated tests in the accounts test module, as listed in the project test plan. The remaining requirements are covered by the written test cases and by the viva script. A requirement is accepted for this submission when the behaviour in section 3 is the behaviour of the source code in the project folder.

# 10. Document approval

| Role | Name | Signature | Date |
|---|---|---|---|
| Group leader | | | |
| Supervisor | | | |
