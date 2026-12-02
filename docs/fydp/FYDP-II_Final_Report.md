:::cover
## University of Southern Punjab
Department of Computer Science
Faculty of Computer Science
BS Computer Science - Final Year Design Project II
# Assignment Reminder System (ARS)
Final Report
18 October 2026
Submission deadline: 19 October 2026
:::

> Before binding, write the session, the registration numbers, and the supervisor's name, then sign the declaration. This report describes the system in the project folder. It does not invent evaluation scores.

| Field | Entry |
|---|---|
| Project title | Assignment Reminder System (ARS) |
| Session | ______________________________ |
| Supervisor | ______________________________ |

| No. | Student name | Registration number |
|---|---|---|
| 1 | Aqsa Malik | |
| 2 | Kashaf Ishfaq | |
| 3 | Rida Zahra | |

# Declaration

We declare that this report and the software submitted with it are our own Final Year Design Project, titled Assignment Reminder System. The sources we compared the design with are listed in the references. We have not presented another group's product as our own.

| Student | Signature | Date |
|---|---|---|
| Aqsa Malik | | |
| Kashaf Ishfaq | | |
| Rida Zahra | | |

# Certificate of approval

This is to certify that the project titled **Assignment Reminder System (ARS)**, submitted by the students named above, has been completed under my supervision and is submitted for FYDP-II evaluation.

| Role | Name | Signature | Date |
|---|---|---|---|
| Supervisor | | | |
| Internal examiner | | | |
| External examiner | | | |
| FYDP coordinator | | | |

# Acknowledgement

We thank the Department of Computer Science at the University of Southern Punjab for the FYDP-I and FYDP-II schedule, and our supervisor for review of the requirements, the design, and the demonstration. We also thank the authors of the open frameworks named in this report. The product was built on those frameworks; the class rules, the reminder policy, and the application itself are the project work.

# Abstract

Students often miss deadlines because their pending work is spread across chat messages and general course sites that do not say which task is urgent or how long it is likely to take. The Assignment Reminder System is a web application that keeps a teacher's class in one place and shows each student a personal work list. A class has a join code. When the teacher publishes an assignment, every enrolled student receives a row with a priority, a rule-based estimate of hours, and a status. Reminders are colour-coded. Work due within 24 hours is high severity, work due within three days is medium, and work due within seven days is low. A high-priority task is raised by one severity step. The same severity is not sent twice. After the deadline, unfinished work becomes overdue, and a late file upload is rejected.

The application also covers the class activities needed to use it as a course tool: quizzes with a timer, a weighted gradebook, announcements, a forum, direct messages, and course materials. Students and teachers register from an official registration list. Five failed logins lock an account for fifteen minutes. Administrators manage users, departments, and subjects on a separate sign-in page.

The implementation is a React interface and a Django REST service. The database is SQLite for a laboratory computer and PostgreSQL when the Docker configuration is used. JSON Web Tokens protect the API. The time estimate is deliberately not a learned model, so the rule can be explained in a viva. Scheduled jobs are optional. A single command generates reminders during the demonstration.

**Keywords:** assignment reminder, priority, time estimate, class join code, Django, React.

# Contents

1. Introduction
2. Review of existing systems
3. Requirements
4. System design
5. Implementation
6. Testing and evaluation
7. Conclusion and future work
8. Record of testing on 18 October 2026
9. How the screens behave
10. API map
11. Database supplied with the source
References
Appendix A. How to run the submitted copy
Appendix B. Demonstration accounts

# List of abbreviations

| Abbreviation | Meaning |
|---|---|
| API | Application programming interface |
| ARS | Assignment Reminder System |
| CSV | Comma-separated values |
| FYDP | Final Year Design Project |
| JWT | JSON Web Token |
| REST | Representational State Transfer |
| SMTP | Simple Mail Transfer Protocol |
| SRS | Software Requirements Specification |
| UI | User interface |

# 1. Introduction

## 1.1 Background

A university class still depends on deadlines. The teacher sets a date. The student has to notice that date among other subjects, decide what to do first, and hand in a file in time. General learning sites store the date, the description, and the upload. They do not, by themselves, tell the student that one task is due tonight, that another can wait a week, or that the description is long enough to need several hours. The student makes that judgement from memory.

The Final Year Design Project takes that judgement and makes it part of the software. ARS is a small class system whose distinguishing functions are priority, an explainable hour estimate, and colour-coded reminders. Around those functions the project supplies the operations a teacher needs in order to run the class: membership, assignments, quizzes, grades, notices, discussion, and files.

## 1.2 Problem statement

Students miss or rush assignments when pending work is not ordered by urgency and effort. Teachers then spend time answering the same question about what is due, and they have no single class boundary if the work was announced in a chat group. A full campus platform solves membership and uploads, but it is heavy to deploy for one project, and it still leaves urgency as a plain date.

The problem addressed here is: provide a class workspace in which each student has a personal assignment row, the row carries priority and an estimated duration, and the system raises a reminder whose severity matches the time remaining and the priority, while still accepting work only before the deadline.

## 1.3 Objectives

1. Provide registration and login bound to an official registration number, with a lockout after repeated failures.
2. Let a teacher create a class and let students join by code.
3. Publish an assignment to every enrolled student.
4. Let the student set priority and see a rule-based estimate of hours.
5. Generate de-duplicated, colour-coded reminders and mark overdue work.
6. Reject file uploads after the deadline.
7. Add quizzes, a weighted gradebook, communication, and course materials so the class can be taught inside ARS.
8. Keep roles separate, document how to install and run the system, and support both a file database and PostgreSQL.

## 1.4 Scope

The system includes the objectives above. It excludes SMS, mobile push notifications, native mobile applications, live voice or video, connectors that pull courses from Moodle or Canvas, and any learned prediction of effort. Email is used for password reset and for announcement mail when an SMTP password is configured. In-app reminders do not depend on email.

## 1.5 Method

The project followed a requirements-and-increment path. FYDP-I fixed the problem, the users, and the rules for estimates and reminders, and recorded them in the SRS. FYDP-II implemented the API and the interface in increments: accounts and classes, then assignments and reminders, then quizzes, grades, communication, and administration. Each increment was checked against the requirement it implemented. The test plan lists the automated checks and the manual viva path.

## 1.6 Organisation of the report

Chapter 2 compares ARS with existing classroom tools and states the gap. Chapter 3 summarises the requirements. Chapter 4 describes the architecture, the modules, the data, and the two rules that define the project. Chapter 5 describes how those parts were built. Chapter 6 describes testing. Chapter 7 states what was achieved and what was left for later. The appendices tell an examiner how to start the submitted copy.

# 2. Review of existing systems

## 2.1 What a class tool usually provides

A learning-management system stores users, courses, resources, assignments, quizzes, and grades. Moodle's activity modules, for example, include assignment, quiz, forum, and a gradebook. Google Classroom and similar products add a course code so a student can join, and they store student work against the assignment. These products are the right comparison for the class half of ARS. They are not the host on which ARS runs. The viva position of this project is that ARS covers the class modules a small course needs, and then adds a reminder policy those products do not centre on.

## 2.2 Moodle

Moodle is a server application used by many universities. A teacher adds an assignment activity with a due date, and students upload files. A quiz activity supports several question types and a time limit. The gradebook combines activity scores. Forums and announcements exist. This is a proven design, and several ARS modules follow the same classroom ideas: one course (called a class here), enrolments, an assignment with a deadline, a quiz attempt, and a weighted final.

Moodle does not, as its core assignment, give each student a personal priority that changes reminder severity, and it does not publish the small word-and-attachment estimate used in this project. Deploying Moodle also brings plugins, themes, and a database the size of a campus product. That is more system than this FYDP set out to operate.

## 2.3 Google Classroom

Google Classroom is simple to join: the teacher shares a class code, and the student sees coursework with a due date. That join-code idea is used in ARS. Classroom is tied to a Google account and to Google's cloud. A student project cannot change Classroom's reminder rule or store the database on a USB for examination. ARS keeps the join code and replaces the cloud lock-in with a Django project the examiners can run locally.

## 2.4 Gap

| Need | Typical LMS or Classroom | ARS |
|---|---|---|
| Join a class with a code | Yes | Yes, 6-character code |
| File submission and a deadline | Yes | Yes, and late uploads are rejected |
| Student priority on each task | Not a first-class field | High, medium, low on the student row |
| Explainable hour estimate | Not provided | Teacher hours, otherwise words, files, and days |
| Severity that changes inside a week | A single due date or a generic mail | 24 hours, 3 days, 7 days, plus priority step-up |
| Same reminder not repeated | Depends on the product | Unique log of student assignment and severity |
| Run in the viva without extra services | Often needs the vendor cloud | SQLite file and one reminder command |

The gap ARS fills is the personal ordering of work: priority, effort, and a severity that an examiner can recompute by hand from the clock.

## 2.5 Technical base

The interface is a single-page application in React. React is a library for building screens from components, which fits a dashboard, a class page, and a quiz page that share one signed-in layout. The server follows the REST style: the browser sends HTTP requests, and the server returns JSON representations of classes, assignments, and notifications. Django and Django REST Framework provide the models, the authentication entry points, and the JSON views. Authentication uses JSON Web Tokens, as specified in RFC 7519, so the browser can call the API without a server-side session for every request. The access token lasts 24 hours.

None of these frameworks decides the reminder windows or the estimate formula. Those are project rules, implemented in two small service modules and tested directly.

# 3. Requirements

## 3.1 Stakeholders

The student wants a short list of what is due and how pressing it is. The teacher wants one class, one code, and files in before the deadline. The administrator wants accounts, departments, and subjects under control. The examiner wants to start the system from the README and see the reminder rule work on the demonstration data.

## 3.2 Functional requirements

The SRS identifies eighteen functional requirements. The ones that define ARS are repeated here in short form.

| ID | Requirement |
|---|---|
| FR-01 | Register from the official list and log in with a JWT. |
| FR-02 | A student cannot create assignments. Administrator login rejects students and teachers. |
| FR-03 | Publishing an assignment creates one row per enrolled student. |
| FR-04 | A class has one join code; a student can enrol only once. |
| FR-05 | The owner can set priority and see status. |
| FR-06 | Hour estimate: teacher value if present, otherwise the word, file, and day rule, minimum 1.0. |
| FR-07 | Upload at least one file before the deadline; reject the upload afterwards. |
| FR-08 | Severity windows of 24 hours, 3 days, and 7 days; high priority raises the level by one step; no duplicate severity. |
| FR-09 | Past the deadline, unfinished work is overdue. |
| FR-10 to FR-16 | Quizzes, communication, materials, weighted grades, administration, reports, and profile. |
| FR-17 | Five failed logins lock the account for 15 minutes. |
| FR-18 | Password reset mail only when SMTP is configured. |

## 3.3 Non-functional requirements

Passwords are hashed. The API rejects calls that have no valid token, except the public authentication endpoints. File uploads are limited to 10 MB each, five files on a submission, and 55 MB for a request. The interface must be usable in Chrome, Edge, and Firefox, including a narrow window. The time zone is Asia/Karachi. The same models must run on SQLite and on PostgreSQL. A production host should place HTTPS in front of the service; the deployment note describes that placement. The reminder job must be safe to run twice.

## 3.4 Users and main scenarios

A new student enters a registration number, receives the official name, sets a password, and signs in. A teacher creates a class and reads out the join code. The student joins. The teacher publishes an assignment due in less than a day. The student sets the priority to high, sees the estimate, and either uploads a file or waits. The teacher runs the reminder command. The student opens Reminders and sees a high-severity item. If the deadline passes with no submission, the row is overdue and a new upload is refused. Separately, the student can sit a timed quiz, and the teacher can open a gradebook that weights assignments and quizzes.

# 4. System design

## 4.1 Architecture

ARS is a three-part system.

1. **Browser application.** React pages for login, dashboards, classes, assignments, quizzes, reminders, reports, and administration. Bootstrap provides the layout. Axios calls the API. A route guard sends each role to an allowed page.
2. **API.** Django with Django REST Framework. JSON in and out. JWT authentication on protected views. Business rules live in service functions, not in the pages.
3. **Database and files.** Relational tables for every record listed in the SRS. Uploaded files under `backend/media`.

In development, Vite on port 5173 proxies `/api` and `/media` to Django on port 8000. In Docker, nginx serves the built interface and proxies `/api` and `/media` to Gunicorn. Celery workers are present in Docker and are not required for the laboratory path.

The browser never reads the database. Every change goes through a view that checks the role first.

## 4.2 Modules

| Django app | Responsibility |
|---|---|
| accounts | User model, registration lookup, login, lockout, profile, password reset, permissions |
| classrooms | Department, subject, class, section, enrolment, join code |
| assignments | Assignment, attachments, student row, submission, change log, estimate, overdue |
| notifications | Severity rule, reminder generation, in-app notification, reminder log |
| quizzes | Quiz, questions, choices, one attempt, automatic marking of objective items |
| gradebook | Weighted percentages, comments, CSV and PDF export |
| communication | Announcements, forum, direct messages |
| content | Materials and download records |
| analytics | Weekly and monthly counts and the report PDF |

The React application mirrors those areas with pages rather than with a second set of business rules. Priority colours, countdowns, and charts are presentation. The numbers they show come from the API.

## 4.3 Database design

The account is a custom user. The login field is the email. The role is student, teacher, or administrator. A registration number is unique when it is present. Lockout is stored as a failure count and a timestamp.

A department has a unique numeric code. A subject belongs to one department and also has a unique numeric code. A class points at one subject; the department is taken from that subject when the class is saved. The class stores the teacher, a unique join code, start and end dates, the grade weights, and an archived flag. A section is an ordered week or topic inside the class. An enrolment pairs a student and a class once.

An assignment belongs to a class and has a deadline, a description, an optional teacher hour figure, and a maximum score. One student-assignment row pairs that assignment with one student and stores priority, status, the computed hours, and the student's adjusted hours. A submission hangs off that row and may have several files, a grade, and feedback.

A notification belongs to a user and optionally to an assignment. It stores severity and whether it has been read. A reminder log stores the student assignment and the severity, and the pair is unique. That uniqueness is the de-duplication rule.

A quiz belongs to a class and optionally to a section. Questions have an order, a type, and points. Choices belong to a question and one or more may be marked correct. An attempt is unique per student per quiz. Answers store the chosen option or the typed text, and the points awarded.

Communication and content follow the same pattern: an announcement and a single forum belong to the class; topics and posts belong to the forum; a direct message has a sender, a recipient, and a read flag; a material is a file or a URL under the class.

Deleting a class cascades to the rows that exist only inside that class. Deleting a department or a subject is blocked while a class still points at it.

## 4.4 The estimate rule

The function `estimate_hours` implements FR-06.

- If the teacher typed a suggested duration, use it, but not less than 0.5 hours.
- Otherwise count the words in the description, count the attachments, and take the whole days until the deadline, clamped to the range 1 through 7.
- hours = (words / 150) + (attachments x 0.5) + (days x 0.5), then round to one decimal place, with a floor of 1.0.

The student may type a different number. Screens show the student's number when it exists. The rule is intentionally transparent. An examiner can recompute it from the description and the deadline without a model file.

## 4.5 The reminder rule

The function `compute_severity` implements FR-08. Let hours left be the deadline minus the current time.

- If the deadline has passed, this function does not assign a future severity. The overdue path handles that row.
- If more than 168 hours remain, there is no reminder yet.
- If 24 hours or fewer remain, the base severity is high.
- If 72 hours or fewer remain, the base severity is medium.
- Otherwise, inside the seven-day window, the base severity is low.
- When the student's priority is high, low becomes medium and medium becomes high.

`generate_reminders` first marks overdue rows. It then skips submitted and completed rows. For every other row it computes one severity and inserts a notification only when the reminder log does not already contain that pair. A second run in the same window therefore adds nothing. The Celery beat schedule calls this every 15 minutes when a worker is running. The command `run_reminders` calls it once.

## 4.6 Gradebook design

Each graded submission is turned into a percentage of that assignment's maximum score. Those percentages are averaged to an assignment percentage. Each submitted quiz with a score is turned into a percentage of the quiz maximum and averaged to a quiz percentage. The class default weight is 60 for assignments and 40 for quizzes. The final is the weighted average of the parts that exist. A missing part is left out. It is not inserted as zero, because the student may not have been graded yet. The teacher can change the two weights on the class.

## 4.7 Security design

The password hasher is Django's. The API uses JWT authentication and refuses anonymous access to class and assignment operations. The interface stores the token and attaches it to later calls. Administrator sign-in is a different route and a different check: a student or teacher token is not enough to enter that screen. Extra rights are explicit flags, and an administrator always has them. The environment file holds the secret key and the optional email password; the file that is safe to copy is the example file. Upload size limits are set in the Django settings. CORS lists the allowed interface origins instead of accepting every site.

## 4.8 Interface design

The unsigned pages are login, administrator login, registration, forgot password, and reset password. The signed-in shell has a sidebar and a content area. Students land on a dashboard of their rows, with filters and a countdown. Teachers land on a workload view. A class page holds sections, materials, assignments, quizzes, announcements, the forum, and grades. The reminder page lists notifications by severity. Reports show weekly or monthly charts. Profile edits the name, the password, and the mail switch. On a narrow screen the sidebar stacks under the header so the same pages remain reachable.

## 4.9 Data dictionary

The tables below are the core of the schema. Audit fields such as `created_at` exist on most rows and are omitted here.

| Table | Fields that carry the rule |
|---|---|
| User | email (unique login), name, role, registration number, password hash, failed login count, locked until, email notifications, three permission flags |
| Department | name, numeric code |
| Subject | name, numeric code, department |
| Classroom | name, subject, department, category, join code, teacher, start and end dates, assignment weight, quiz weight, archived |
| Enrollment | student, classroom; the pair is unique |
| Assignment | classroom, title, description, deadline, teacher suggested hours, max score, created by |
| StudentAssignment | assignment, student, priority, status, estimated hours, student adjusted hours |
| Submission | student assignment, submitted at, grade, feedback, graded by |
| Notification | user, assignment, title, message, severity, channel, is read |
| ReminderLog | student assignment, severity; the pair is unique |
| Quiz / Question / Choice | class, time limit, question type, prompt, points, choice text, correct flag |
| QuizAttempt | quiz, student (one attempt), started at, submitted at, auto score, score |

## 4.10 Worked examples

These examples use the formulas in sections 4.4 and 4.5 so an examiner can check them by hand.

**Estimate, no teacher hours.** The description has 300 words, there are 2 attachments, and the deadline is 5 days away. Days are already inside the clamp of 1 to 7.

hours = (300 / 150) + (2 x 0.5) + (5 x 0.5) = 2.0 + 1.0 + 2.5 = 5.5

**Estimate, teacher hours present.** The teacher enters 1.2. The word count is ignored. The stored estimate is 1.2.

**Reminder, seeded assignment.** The demo deadline is about 20 hours ahead and the default priority is medium. Twenty hours is inside the 24-hour window, so the severity is high.

**Reminder, high priority further out.** A deadline 5 days away is 120 hours. That is inside 7 days and outside 3 days, so the base severity is low. High priority raises low to medium. The student therefore sees a medium reminder, not a low one.

**Duplicate run.** After the high reminder is stored, a second call of `run_reminders` finds the reminder log and inserts nothing more until the severity changes, for example when the deadline passes and the row becomes overdue.

# 5. Implementation

## 5.1 Environment

The development machine used for this submission is Windows. Python 3.12 runs the API inside a virtual environment. Node.js 22 builds the interface. The dependency lists are `backend/requirements.txt` and `frontend/package.json`. The README is the procedure an examiner follows: create the environment file, install both dependency sets, migrate, seed, and start the two processes.

Docker Compose is the second procedure. It starts PostgreSQL 16, Redis 7, the API under Gunicorn, a Celery worker, Celery beat, and an nginx image that serves the built interface on port 5173.

## 5.2 Accounts

The user model extends Django's authentication base so that email is the username and the role is a required field. Registration does not trust the browser to choose the role. The server looks up the registration number on the configured student sheet and then the teacher sheet. A hit returns the official name, email, and role. Registration then stores the password hash and issues tokens. Login checks the lock. A failure increments the counter. The fifth failure sets `locked_until` to fifteen minutes ahead. Success clears the counter.

The administrator account is seeded, or created with Django's superuser command. The public registration path cannot produce one. The user-administration screen can change roles and the three extra flags, and it refuses to demote the final administrator.

## 5.3 Classes and assignments

Saving a class copies the department from the chosen subject and, if no code was supplied, generates a six-character code that is not already in use. Join and enrol-by-email both create an enrolment row. The unique pair of student and class stops a double join.

Creating an assignment writes the assignment, saves any teacher files, writes a change-log row, and inserts student rows for current enrolments. The estimate function runs at that moment and stores its result on each row. Submission checks the clock against the deadline before it stores files. The status becomes submitted only after the files are accepted. Grading stores the score, the feedback, the teacher, and the time.

## 5.4 Reminders and reports

The notification service is the only place that decides severity. Views do not reimplement the windows. The reminder screen reads the notification table. Analytics queries count rows by status for the signed-in student, or for the teacher's own assignments, over seven or thirty days, and return a daily series the charts can plot. ReportLab builds the downloadable PDF on the server, which is the same library used for the gradebook export.

## 5.5 Quizzes, grades, communication, and materials

A quiz stores questions in order. Starting an attempt creates the one allowed attempt. On submit, or when the client reports that the timer has ended, objective answers are compared with the correct choice and points are stored. Subjective answers wait for the teacher on the results page.

The gradebook service performs the averages in section 4.6 and returns one row per enrolled student. Export reuses those figures.

An announcement creates a low-severity in-app notice for enrolled students and attempts mail when the user allows it and SMTP is configured. The forum is created with the class. Direct messages are rows, not a socket channel. A material of kind file is stored under the media root; a download both increments the counter and inserts a download row.

## 5.6 What was deliberately not built

SMS and push would need a telecom or device account and would hide the reminder rule behind a vendor. A Moodle plugin would make the FYDP depend on another product's version. A learned estimate would need a dataset this project does not have, and it would be harder to defend than the formula in section 4.4. Those exclusions match the SRS.

# 6. Testing and evaluation

## 6.1 Strategy

Testing has three layers. Automated tests call the API and the rule functions. Written test cases list the steps and the expected result for every area, including cases that need the registration sheet. A manual script is the viva: the examiner can follow it in about twelve minutes on the seeded data. The project did not run a formal user study, and this report does not claim one.

## 6.2 Automated coverage

The Django tests assert the following:

| Check | Expected result |
|---|---|
| Register and login | Tokens are returned |
| Five bad passwords | The account is locked |
| Student creates an assignment | Rejected |
| Join code | The student is enrolled |
| Create assignment | One student row per enrolment |
| Estimate | Teacher hours win; otherwise the heuristic is at least 1 hour |
| Past deadline | Unfinished work becomes overdue |
| Severity | 24 hours, 3 days, and 7 days match high, medium, and low; high priority escalates |
| Second reminder run | No extra rows |

The full step list is in `docs/TEST_CASES.md` and in `docs/ARS_Test_Cases.pdf`. The plan is in `docs/TEST_PLAN.md`.

## 6.3 Manual acceptance

The user-acceptance list on the test plan covers login and registration, both dashboards, assignment creation, priority and status, reminder colours, charts and PDF download, profile and password, three desktop browsers, and a phone-width layout. The viva script walks an administrator through users, a teacher through the seeded class, materials, a submission, a quiz, announcements, the forum, and the gradebook, then a student through reminders. That script is the demonstration this submission expects.

## 6.4 How an examiner can recompute the rules

On the seeded assignment the deadline is about twenty hours ahead, so a medium-priority student falls in the high window (24 hours or fewer). A high priority on a task five days away moves a low base up to medium. Both statements are the tests named above, and both can be repeated from the Reminders screen after `python manage.py run_reminders`.

## 6.5 Limits of the evaluation

The automated tests that were written are the checks in section 6.2. They do not replace a department's own run on the examination machine. Browser layout was reviewed against the acceptance list; this report does not attach a set of signed user-test forms. Email delivery cannot be shown unless the examiner supplies an SMTP password. The reminder behaviour itself does not need that password.

## 6.6 Traceability

| Requirement | Implementation | Check |
|---|---|---|
| FR-01 Register and login | `accounts` views and sheet lookup | Automated register and login test |
| FR-02 Role restriction | Assignment views and admin login | Automated student-cannot-create test |
| FR-03 Fan-out | Assignment create view | Automated fan-out test |
| FR-04 Join code | `classrooms` enrolment | Automated join test |
| FR-06 Estimate | `assignments/services.py` | Automated estimate test |
| FR-07 On-time upload | `SubmitAssignmentView` | Manual case; late call returns an error |
| FR-08 Severity | `notifications/services.py` | Automated window and escalation tests |
| FR-09 Overdue | `mark_overdue` | Automated overdue test |
| FR-10 to FR-16 | Quiz, gradebook, communication, content, analytics, profile pages | Written cases and the viva script |
| FR-17 Lockout | Login view, five failures, 15 minutes | Automated lockout test |
| NFR password and token | Django hasher and SimpleJWT | Tokens returned; password not in the response |

# 7. Conclusion and future work

## 7.1 Conclusion

ARS meets the problem stated in chapter 1. A teacher can open a class, share a code, and publish work to every enrolled student. A student can order that work by priority, read an estimate that has a written formula, submit files before the deadline, and receive a reminder whose colour follows the 24-hour, 3-day, and 7-day windows. Unfinished work becomes overdue, and a late upload is refused. Around that core, the system now holds quizzes, a weighted gradebook, announcements, a forum, messages, materials, and administration, which is enough to demonstrate a class without attaching ARS to Moodle.

The design stays portable. The same code uses a SQLite file or PostgreSQL. The viva does not depend on Redis, SMS, or a push provider. The README, the SRS, the allocation form, and the progress report accompany the source code and the database file, which is the submission set required for 19 October 2026.

## 7.2 Future work

- Optional SMS or push as a second channel, leaving the in-app rule unchanged.
- Honouring a per-assignment late policy, if the department later wants a penalty instead of a hard stop. The data field exists; the submit path currently always rejects a late file.
- A calendar export of deadlines.
- A larger pilot with a real course, which this FYDP did not claim to have completed.
- Connectors to an existing campus platform, only after ARS itself is accepted.

# 8. Record of testing on 18 October 2026

The backend files were compiled with Python's compileall. No syntax error was reported. Django's system check reported no issues. The test command was then run from the `backend` directory:

```
python manage.py test
```

Django built a temporary database, executed 23 tests in 23.8 seconds, printed OK, and deleted the temporary database. The tests are all in `accounts/tests.py`. Their names and the rule each one fixes are listed in the progress report and repeated here so this volume stands alone.

| Result | Test |
|---|---|
| Pass | test_parses_student_and_teacher_headers |
| Pass | test_register_and_login |
| Pass | test_register_teacher_from_sheet |
| Pass | test_unknown_registration_number |
| Pass | test_duplicate_registration |
| Pass | test_lockout_after_five_failures |
| Pass | test_student_cannot_create_assignment |
| Pass | test_join_code_enrolls_student |
| Pass | test_create_fans_out_and_estimates_time |
| Pass | test_overdue_marking |
| Pass | test_severity_windows |
| Pass | test_reminder_generation_dedupes |
| Pass | test_estimate_uses_teacher_hours |
| Pass | test_cannot_self_register_as_admin |
| Pass | test_student_cannot_list_users |
| Pass | test_admin_can_list_users_and_grant_rights |
| Pass | test_cannot_demote_last_admin |
| Pass | test_department_crud_and_class_link |
| Pass | test_submit_and_reject_late |
| Pass | test_mcq_autograde |
| Pass | test_announcement_notifies |
| Pass | test_gradebook_weights |
| Pass | test_material_download_increments |

This run does not execute the browser. The manual catalogue in `docs/TEST_CASES.md` has eleven sections: authentication, users and rights, departments, subjects, classes, assignments, quizzes and the gradebook, reminders, reports, profile, and cross-cutting security. An examiner who follows the viva script covers the same path with the seeded accounts.

# 9. How the screens behave

The sidebar brand line reads Assignify. The system name is Assignment Reminder System. After login the home page depends on the role.

A student opens `/student` and sees personal rows, filters, and a countdown. Classes are under `/classes`. Joining asks for the code and refuses a second enrolment. The assignment page shows priority, the effective hour estimate, and an upload control. If the deadline has passed, the API returns the error "Late submissions are not allowed." Reminders are listed at `/reminders`. Reports at `/reports` plot the weekly or monthly series. Profile updates the name, the password, and whether announcement mail is wanted.

A teacher opens `/teacher`, creates a class from a department and a subject, and reads the join code on the class page. Create assignment and create quiz are separate routes, `/assignments/new` and `/quizzes/new`. The teacher assignment page shows submitted files. Quiz results show the automatic score and leave short answers and essays for a mark. The class grades tab shows assignment percentage, quiz percentage, and the weighted final, and it exports CSV or PDF.

An administrator signs in only at `/admin-login`. The users screen creates accounts and sets rights. Department and subject screens maintain numeric codes and list the classes that use them. A student or teacher who opens the administrator sign-in is rejected.

The class page also holds announcements, the forum, and materials. A file material increments `download_count` when it is downloaded. Direct messages are accepted by `/api/communication/messages/`. There is no Messages item in the sidebar, so the demonstration uses announcements and the forum.

# 10. API map

| Prefix | Purpose |
|---|---|
| /api/auth/register/ and /api/auth/lookup/ | Registration against the official list |
| /api/auth/login/ and /api/auth/token/refresh/ | Tokens |
| /api/auth/me/ and /api/auth/change-password/ | Profile |
| /api/auth/forgot-password/ and /api/auth/reset-password/ | Reset, when SMTP is configured |
| /api/auth/users/ | Administration of accounts |
| /api/classes/ and /api/classes/join/ | Classes and the join code |
| /api/assignments/teacher/ and /api/assignments/student/ | Publish, list, submit, grade |
| /api/notifications/ and /api/notifications/run/ | Read reminders and generate them |
| /api/analytics/ and /api/analytics/pdf/ | Figures and the report PDF |
| /api/quizzes/ | Create, start, submit, results |
| /api/communication/ | Announcements, forum, messages |
| /api/content/ | Materials and downloads |
| /api/gradebook/ | Weighted sheet |

Calls without a bearer token receive 401. Calls by the wrong role receive 403. The Vite development server proxies `/api` and `/media` to port 8000, so the browser uses a relative `/api` address.

# 11. Database supplied with the source

The file `backend/db.sqlite3` in the submission is a SQLite 3 database of about 508 KB. It is not a text file. Opening it in an editor shows binary characters; that is the normal appearance of a database, not a damaged document. Opened with SQLite it contains 36 tables. Counts taken on 18 October 2026 include 5 users, 6 departments, 7 subjects, 5 classes, 5 enrolments, 2 assignments, 3 student rows, 2 submissions, 3 quizzes, 5 questions, 2 quiz attempts, 1 announcement, 1 material, and 2 notifications.

Tables with zero rows are still part of the schema. Examples are direct messages, grade comments, and Django sessions. The seed command does not invent those rows. Migrations create the tables so the features can be used after submission.

The same file is copied to `Database/db.sqlite3` in the USB folder so it can be found without entering the source tree. Running `migrate` and `seed_demo` again refreshes it. The seed command resets the three demonstration passwords documented in Appendix B.

# References

1. IEEE, IEEE Std 830-1998, IEEE Recommended Practice for Software Requirements Specifications. New York: IEEE, 1998.
2. M. Jones, J. Bradley, and N. Sakimura, "JSON Web Token (JWT)," RFC 7519, IETF, May 2015.
3. R. T. Fielding, "Architectural Styles and the Design of Network-based Software Architectures," Ph.D. dissertation, University of California, Irvine, 2000.
4. Django Software Foundation, "Django documentation," https://docs.djangoproject.com/.
5. Encode, "Django REST Framework documentation," https://www.django-rest-framework.org/.
6. Meta Open Source, "React documentation," https://react.dev/.
7. The Bootstrap Authors, "Bootstrap documentation," https://getbootstrap.com/docs/.
8. Moodle HQ, "Moodle documentation," https://docs.moodle.org/.
9. PostgreSQL Global Development Group, "PostgreSQL documentation," https://www.postgresql.org/docs/.
10. Vite team, "Vite documentation," https://vite.dev/.

# Appendix A. How to run the submitted copy

The authoritative steps are in `README.md` at the root of the project. In short, on Windows:

1. Install Python 3.12 and Node.js 22.
2. Copy `backend/.env.example` to `backend/.env` and leave the database URL on SQLite.
3. Create a virtual environment, activate it, and run `pip install -r requirements.txt` inside `backend`.
4. Run `npm install` inside `frontend`.
5. From `backend`, run `python manage.py migrate` and `python manage.py seed_demo`.
6. Start `python manage.py runserver` in one terminal and `npm run dev` in another.
7. Open http://localhost:5173.

If `backend/db.sqlite3` is already on the USB, step 5 has already been done and can be repeated safely. The seed command updates the demonstration accounts rather than requiring an empty file.

To show reminders during the viva, from `backend` run `python manage.py run_reminders`.

# Appendix B. Demonstration accounts

| Role | Email | Password | Page |
|---|---|---|---|
| Administrator | admin@ars.edu | Admin123! | /admin-login |
| Teacher | teacher@ars.edu | Teacher123! | /login |
| Student | student@ars.edu | Student123! | /login |

The seeded class is named BSCS Final Year and is owned by the teacher account. It includes a subject, an assignment due in about twenty hours, a quiz, an announcement, and a course material. These records are examination data. They are not personal records of the project group.
