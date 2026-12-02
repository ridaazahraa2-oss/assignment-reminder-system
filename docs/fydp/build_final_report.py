"""Build the BS Computer Science FYDP final report for ARS as DOCX and PDF.

Follows the department final-report outline, the ISP thesis front matter,
and the project-report writing guide. Run:

    .venv\\Scripts\\python.exe docs\\fydp\\build_final_report.py
"""

from __future__ import annotations

from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm, inch
from reportlab.platypus import (
    PageBreak,
    Paragraph,
    Preformatted,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

OUT = Path(__file__).resolve().parents[2] / "submission"
TITLE = "Assignment Reminder System (ARS)"
STUDENTS = ["Aqsa Malik", "Kashaf Ishfaq", "Rida Zahra"]


def P(text):
    return ("p", text)


def H(level, text):
    return ("h", level, text)


def B(text):
    return ("b", text)


def T(caption, headers, rows):
    return ("t", caption, headers, rows)


def C(text):
    return ("c", text)


BLOCKS = [
    ("cover",),
    H(1, "Author's declaration"),
    P("We declare that this final report, Assignment Reminder System (ARS), is our own Final Year Design Project for the degree of BS Computer Science. The sources we used are listed in the references. We have not presented another group's product as our own. This is a true copy of the report, including the revisions accepted for the FYDP-II submission of 19 October 2026. We understand that the department may keep an electronic copy."),
    T(
        "Table 1. Authors",
        ["Student", "Registration number", "Signature"],
        [[name, "", ""] for name in STUDENTS],
    ),
    P("Supervisor name: ______________________________    Signature: ______________________________"),
    H(1, "Abstract"),
    P("Students miss assignment deadlines when pending work is scattered across chat groups and course sites that show a date but not which task is urgent or how long it is likely to take. The Assignment Reminder System is a web application for one university class. A teacher creates a class and shares a six-character join code. Each enrolled student receives a personal row for every published assignment, with a priority of high, medium, or low, a rule-based estimate of hours, and a colour-coded reminder. Work due within 24 hours is high severity, work due within three days is medium, and work due within seven days is low. High priority raises that severity by one step. The same severity is not stored twice. After the deadline, unfinished work becomes overdue and a late file upload is rejected."),
    P("The system also supports quizzes with a timer, a weighted gradebook, announcements, a class forum, course materials, and administration of users, departments, and subjects. Students and teachers register from an official registration list. Five failed logins lock an account for fifteen minutes. The interface is React. The API is Django. The submitted database is a SQLite file, and the same models run on PostgreSQL under Docker. On 18 October 2026 the automated suite ran 23 tests and reported no failures. The distinguishing result is not a learned model. It is a reminder rule an examiner can recompute from the clock."),
    P("Keywords: assignment reminder, student priority, time estimate, class join code, Django."),
    H(1, "Acknowledgements"),
    P("We thank the Department of Computer Science at the University of Southern Punjab for the FYDP-I and FYDP-II schedule, and our supervisor for review of the requirements and the demonstration. The supervisor's name is written on the declaration page before binding. We also thank our families for their support during the project. The open frameworks named in the references supplied the web stack. The class rules, the estimate, and the reminder policy are the project work."),
    H(1, "Table of contents"),
    P("The contents below follow the department final-report outline. Front matter is unnumbered. The body starts at Introduction."),
    C("1. Introduction\n1.1 Background\n1.2 Problem statement\n1.3 Objectives\n1.4 Scope\n1.5 Significance\n2. Literature review\n2.1 Review of related work\n2.2 Gap analysis\n3. Methodology\n3.1 Project design\n3.2 Technology stack\n3.3 Implementation\n3.4 Testing\n4. System design\n4.1 Design overview\n4.2 Architecture\n4.3 Data design\n5. Results and discussion\n5.1 Results\n5.2 Discussion\n6. Conclusion\n6.1 Summary\n6.2 Contributions\n6.3 Future work\n6.4 Reflection\n7. References\n8. Appendices\n9. Glossary\n10. Implementation and deployment plan\n11. User guide"),
    H(1, "List of tables"),
    C("Table 1. Authors.\nTable 2. Comparison of class tools.\nTable 3. Technology stack.\nTable 4. Core data records.\nTable 5. Functional requirements and the tests that exercise them.\nTable 6. Automated test results on 18 October 2026.\nTable 7. Seeded database counts.\nTable 8. Implementation milestones.\nTable 9. Deployment steps for the submitted copy."),
    H(1, "List of acronyms"),
    T(
        "Table of acronyms",
        ["Acronym", "Meaning"],
        [
            ["API", "Application programming interface"],
            ["ARS", "Assignment Reminder System"],
            ["FYDP", "Final Year Design Project"],
            ["JWT", "JSON Web Token"],
            ["REST", "Representational State Transfer"],
            ["SMTP", "Simple Mail Transfer Protocol"],
            ["SRS", "Software Requirements Specification"],
            ["UI", "User interface"],
        ],
    ),
    H(1, "1. Introduction"),
    H(2, "1.1 Background"),
    P("A university class still depends on deadlines. The teacher sets a date. The student has to notice that date among other subjects, decide what to do first, and hand in a file on time. A learning site stores the date and the upload. It does not, by itself, tell the student that one task is due tonight, that another can wait a week, or that the description is long enough to need several hours. ARS makes that judgement part of the software. The sidebar of the running application reads Assignify. The product name in this report is Assignment Reminder System."),
    H(2, "1.2 Problem statement"),
    P("Students miss or rush assignments when pending work is not ordered by urgency and effort. Teachers then answer the same question about what is due, and they have no single class boundary if the work was announced in a chat group. A full campus platform solves membership and uploads, but it is heavy to deploy for one project, and it still leaves urgency as a plain date. The problem addressed here is to provide a class workspace in which each student has a personal assignment row, the row carries priority and an estimated duration, and the system raises a reminder whose severity matches the time remaining and the priority, while accepting work only before the deadline."),
    H(2, "1.3 Objectives"),
    B("Provide registration and login bound to an official registration number, with a lockout after repeated failures."),
    B("Let a teacher create a class and let students join by a code, once only."),
    B("Publish an assignment to every enrolled student."),
    B("Let the student set priority and see a rule-based estimate of hours."),
    B("Generate de-duplicated, colour-coded reminders and mark overdue work."),
    B("Reject file uploads after the deadline."),
    B("Add quizzes, a weighted gradebook, communication, and course materials so a class can be taught inside ARS."),
    B("Keep roles separate, document how to run the system, and support both a file database and PostgreSQL."),
    H(2, "1.4 Scope"),
    P("The system includes the objectives above. It excludes SMS, mobile push notifications, native mobile applications, live voice or video, and connectors that pull courses from Moodle or Canvas. Email is used for password reset and for announcement mail only when an SMTP password is configured. In-app reminders do not depend on email. Direct messages are stored by the API. The sidebar does not contain a separate Messages item. The demonstration uses announcements and the class forum."),
    P("The time estimate is a fixed rule, not a trained model. A learned estimate would need a dataset this project does not have, and it would be harder to defend in a viva than a formula the examiner can recompute."),
    H(2, "1.5 Significance"),
    P("The practical significance is a class that can be demonstrated on a laboratory computer from one database file and two processes. The academic significance is the reminder policy. Severity is a function of hours remaining and of the student's own priority, and a second run in the same window adds nothing. That policy is small enough to test directly and specific enough that a general learning site does not already centre on it."),
    H(1, "2. Literature review"),
    H(2, "2.1 Review of related work"),
    P("A learning-management system stores users, courses, resources, assignments, quizzes, and grades. Moodle's activity modules include assignment, quiz, forum, and a gradebook [1]. Google Classroom adds a class code so a student can join, and it stores student work against the assignment. These products are the right comparison for the class half of ARS. They are not the host on which ARS runs. ARS is a separate web application."),
    P("The interface is a single-page application in React [2]. The server follows the REST style described by Fielding: the browser sends HTTP requests and the server returns representations of classes, assignments, and notifications [3]. Django and Django REST Framework provide the models and the JSON views [4], [5]. Authentication uses JSON Web Tokens as specified in RFC 7519, so the browser can call the API without a server session on every request [6]. The access token lasts 24 hours."),
    H(2, "2.2 Gap analysis"),
    P("Moodle and Classroom store a due date. They do not give each student a personal priority that changes reminder severity, and they do not publish the word-and-attachment estimate used here. Classroom is also tied to a vendor cloud, so an examiner cannot copy the database onto a USB and run it locally. ARS keeps the join-code idea and replaces the cloud lock-in with a Django project."),
    T(
        "Table 2. Comparison of class tools",
        ["Need", "Typical LMS or Classroom", "ARS"],
        [
            ["Join a class with a code", "Yes", "Yes, six characters"],
            ["File submission and a deadline", "Yes", "Yes, and late uploads are rejected"],
            ["Student priority on each task", "Not a first-class field", "High, medium, or low"],
            ["Explainable hour estimate", "Not provided", "Teacher hours, otherwise words, files, and days"],
            ["Severity inside a week", "A single due date", "24 hours, 3 days, 7 days, plus a priority step"],
            ["Same reminder not repeated", "Depends on the product", "Unique log of student row and severity"],
            ["Viva without a vendor cloud", "Often needs the vendor", "SQLite file and one reminder command"],
        ],
    ),
    H(1, "3. Methodology"),
    H(2, "3.1 Project design"),
    P("The project followed an incremental lifecycle, which matches the department split between FYDP-I and FYDP-II. FYDP-I fixed the problem, the users, and the rules for estimates and reminders, and recorded them in the Software Requirements Specification. FYDP-II implemented the API and the interface in increments: accounts and classes, then assignments and reminders, then quizzes, grades, communication, and administration. Each increment was checked against the requirement it implemented. A formal user study with a live course was not part of the method, and this report does not claim one."),
    P("Three feasibility checks were applied before the stack was frozen. Technical feasibility holds because the rules are ordinary database transactions and a short function of the clock. Python, Django, and React are tools already taught in the degree. Operational feasibility holds because a teacher can run a class with a join code, and the viva path does not need Redis, SMS, or a paid push service. Economic feasibility holds because the submitted copy uses SQLite, which has no licence fee, and the optional Docker stack uses published images. No hardware beyond a laboratory PC is required."),
    H(2, "3.2 Technology stack"),
    T(
        "Table 3. Technology stack",
        ["Layer", "Choice", "Why it was chosen"],
        [
            ["Interface", "React 19, Vite, Bootstrap 5", "Separate screens share one signed-in layout"],
            ["API", "Django 5, Django REST Framework", "Models, migrations, and JSON views in one project"],
            ["Authentication", "SimpleJWT, 24-hour access token", "The browser calls the API without a session"],
            ["Database", "SQLite 3, or PostgreSQL 16", "One file for the USB; the same models on a server"],
            ["Jobs", "Celery and Redis, optional", "The reminder command runs without them"],
            ["Documents", "ReportLab", "Gradebook PDF and analytics PDF"],
        ],
    ),
    H(2, "3.3 Implementation"),
    P("Development was on Windows. Python 3.12 runs the API inside a virtual environment. Node.js 22 builds the interface. Dependencies are listed in backend/requirements.txt and frontend/package.json. The account model uses email as the login name. Registration does not trust the browser to choose the role. The server looks up the registration number on the official student list and then the teacher list. Public registration cannot create an administrator."),
    P("Saving a class copies the department from the chosen subject and generates a join code when none was supplied. Creating an assignment writes one student row per current enrolment and stores the estimate. Submission checks the clock before it stores files. The notification service is the only place that decides severity. Views do not reimplement the windows."),
    H(2, "3.4 Testing"),
    P("Testing has three layers. Automated tests call the API and the rule functions. A written catalogue in docs/TEST_CASES.md lists manual steps for eleven areas: authentication, users, departments, subjects, classes, assignments, quizzes and the gradebook, reminders, reports, profile, and security. A viva script walks an examiner through the seeded data in about twelve minutes. On 18 October 2026, python manage.py test ran 23 tests in 23.8 seconds and reported OK. Django's system check reported no issues. The browser catalogue was not executed as a signed user study."),
    H(1, "4. System design"),
    H(2, "4.1 Design overview"),
    P("ARS has three parts. The browser holds the screens. The API checks the role and applies the rules. The database and the media folder store records and uploaded files. The browser never reads the database. At the context level, a student, a teacher, and an administrator send requests to ARS, and ARS reads and writes the database and the media files. A second run of the reminder job reads the reminder log before it writes, which is what stops duplicates."),
    H(2, "4.2 Architecture"),
    P("In development, Vite on port 5173 proxies /api and /media to Django on port 8000. In Docker, nginx serves the built interface and proxies those paths to Gunicorn. Celery workers are present in Docker and are not required for the laboratory path. Protected calls send Authorization: Bearer followed by the access token. A missing token receives HTTP 401. The wrong role receives HTTP 403."),
    P("The Django applications are accounts, classrooms, assignments, notifications, quizzes, gradebook, communication, content, and analytics. React pages mirror those areas. Priority colours, countdowns, and charts are presentation. The numbers they show come from the API."),
    H(2, "4.3 Data design"),
    P("The account is a custom user. The role is student, teacher, or administrator. A registration number is unique when it is present. Lockout is a failure count and a timestamp. A department and a subject each have a unique numeric code. A subject belongs to one department. A class points at one subject, and the department is copied from that subject when the class is saved. An enrolment pairs a student and a class once."),
    P("An assignment belongs to a class and has a deadline, a description, an optional teacher hour figure, and a maximum score. One student-assignment row stores priority, status, the computed hours, and the student's adjusted hours. A submission hangs off that row. A reminder log stores the student assignment and the severity, and that pair is unique. A quiz attempt is unique per student per quiz. Deleting a class cascades to the rows that exist only inside that class. Deleting a department or a subject is blocked while a class still points at it."),
    T(
        "Table 4. Core data records",
        ["Record", "Fields that carry the rule"],
        [
            ["User", "Email, role, registration number, lockout, extra rights"],
            ["Classroom", "Subject, join code, teacher, grade weights"],
            ["Student assignment", "Priority, status, estimated hours, adjusted hours"],
            ["Reminder log", "Student assignment and severity, unique together"],
            ["Quiz attempt", "One attempt per student, automatic score, teacher score"],
        ],
    ),
    P("If the teacher has entered a suggested duration, the estimate is that number and is not below 0.5 hours. Otherwise, with W words in the description, A attachments, and D whole days until the deadline clamped between 1 and 7:"),
    P("H = max(1.0, round(W / 150 + 0.5 A + 0.5 D, 1))    (1)"),
    P("Equation (1) is the estimate used when the teacher has not typed a duration. The student may store a different figure. Screens show the student's figure when it exists."),
    P("Severity uses the hours remaining. More than 168 hours produces no reminder yet. Twenty-four hours or fewer is high. Seventy-two hours or fewer is medium. Otherwise, inside seven days, the base severity is low. When the priority is high, low becomes medium and medium becomes high. A worked case: 300 words, 2 attachments, and 5 days give H = 2.0 + 1.0 + 2.5 = 5.5. A deadline 20 hours away at medium priority is high severity, which is the seeded demonstration assignment."),
    P("The gradebook turns each graded submission into a percentage of that assignment's maximum, averages those percentages, and does the same for submitted quizzes. The class default weight is 60 for assignments and 40 for quizzes. A missing part is left out. It is not inserted as zero."),
    H(1, "5. Results and discussion"),
    H(2, "5.1 Results"),
    P("The objectives in section 1.3 are met in the source tree submitted with this report. A teacher can open a class, share a code, and publish work to every enrolled student. A student can set priority, read an estimate that follows Equation (1), submit files before the deadline, and receive a reminder whose colour follows the 24-hour, 3-day, and 7-day windows. Unfinished work becomes overdue, and a late upload is refused with the message that late submissions are not allowed."),
    T(
        "Table 5. Functional requirements and the tests that exercise them",
        ["Requirement", "Automated test"],
        [
            ["Register and login", "test_register_and_login, test_register_teacher_from_sheet"],
            ["Unknown registration", "test_unknown_registration_number"],
            ["Student cannot create an assignment", "test_student_cannot_create_assignment"],
            ["Join code", "test_join_code_enrolls_student"],
            ["Fan-out and estimate", "test_create_fans_out_and_estimates_time"],
            ["Teacher hours override", "test_estimate_uses_teacher_hours"],
            ["Late upload rejected", "test_submit_and_reject_late"],
            ["Severity windows", "test_severity_windows"],
            ["No duplicate reminder", "test_reminder_generation_dedupes"],
            ["Overdue", "test_overdue_marking"],
            ["Lockout after five failures", "test_lockout_after_five_failures"],
            ["Last administrator protected", "test_cannot_demote_last_admin"],
            ["Quiz auto-grade", "test_mcq_autograde"],
            ["Gradebook weights", "test_gradebook_weights"],
            ["Material download count", "test_material_download_increments"],
        ],
    ),
    T(
        "Table 6. Automated test results on 18 October 2026",
        ["Command", "Result"],
        [
            ["python manage.py test", "23 tests, OK, 23.8 seconds"],
            ["Django system check", "No issues"],
            ["Python compile of the backend", "No syntax errors"],
        ],
    ),
    T(
        "Table 7. Seeded database counts",
        ["Table", "Rows"],
        [
            ["Users", "5"],
            ["Departments", "6"],
            ["Subjects", "7"],
            ["Classes", "5"],
            ["Enrolments", "5"],
            ["Assignments", "2"],
            ["Student assignment rows", "3"],
            ["Submissions", "2"],
            ["Quizzes", "3"],
            ["Questions", "5"],
            ["Quiz attempts", "2"],
            ["Notifications", "2"],
        ],
    ),
    P("The file backend/db.sqlite3 is about 508 KB and contains 36 tables. Tables with zero rows, such as direct messages and grade comments, are created by migrations. The seed command does not invent those rows. Opening the file in a text editor shows binary characters. That is the normal appearance of a SQLite database."),
    H(2, "5.2 Discussion"),
    P("The test result matches the design. The rules that define ARS, which are the estimate, the severity windows, the duplicate check, the late upload, and the lockout, are the rules the automated tests call. The class tools around them, which are quizzes, the gradebook, announcements, and materials, have one automated test each. Browser layout was reviewed against the acceptance list in the test plan. This report does not attach a set of signed user-test forms, and it does not claim that children or a pilot class preferred the system. Email delivery cannot be shown unless the examiner supplies an SMTP password. The reminder behaviour does not need that password."),
    P("One discrepancy is worth stating. The assignment record has an allow-late flag. The submit path does not honour it. Every late upload is rejected. The flag is reserved for a later policy. The report states the behaviour of the code, not the behaviour the flag might suggest."),
    H(1, "6. Conclusion"),
    H(2, "6.1 Summary"),
    P("ARS is a class workspace whose distinguishing functions are priority, an explainable hour estimate, and colour-coded reminders. Around those functions the project supplies membership, assignments, quizzes, grades, notices, discussion, and files. The same code uses a SQLite file or PostgreSQL. The viva does not depend on Redis or a push provider."),
    H(2, "6.2 Contributions"),
    P("The contribution a marker can check is the reminder policy and Equation (1), together with a running system that applies them to every enrolled student. The join code, the fan-out of student rows, the rejection of late files, and the weighted gradebook are the class machinery required to show that policy in a demonstration rather than on a slide."),
    H(2, "6.3 Future work"),
    B("Optional SMS or push as a second channel, leaving the in-app rule unchanged."),
    B("A per-assignment late policy, if the department later wants a penalty instead of a hard stop."),
    B("A calendar export of deadlines."),
    B("A pilot with a real course. This FYDP did not complete one."),
    B("A connector to a campus platform, only after ARS itself is accepted."),
    H(2, "6.4 Reflection"),
    P("The decision that aged best was to keep the estimate as a formula. Early discussion considered a learned prediction. It would have needed marks and completion times we did not have, and a viva question would have been harder to answer. The decision that cost the most time was the width of the class tools. Quizzes, the gradebook, and the forum were added so a teacher could stay inside ARS. They are useful, and they are not the idea that separates this project from Moodle. A tighter scope would have left more time for a small pilot. We would start the next project by freezing the one rule that must be tested, and by writing that test before the surrounding screens."),
    H(1, "7. References"),
    P("[1] Moodle HQ, Moodle documentation. [Online]. Available: https://docs.moodle.org/"),
    P("[2] Meta Open Source, React documentation. [Online]. Available: https://react.dev/"),
    P("[3] R. T. Fielding, \"Architectural Styles and the Design of Network-based Software Architectures,\" Ph.D. dissertation, Univ. of California, Irvine, CA, USA, 2000."),
    P("[4] Django Software Foundation, Django documentation. [Online]. Available: https://docs.djangoproject.com/"),
    P("[5] Encode, Django REST framework documentation. [Online]. Available: https://www.django-rest-framework.org/"),
    P("[6] M. Jones, J. Bradley, and N. Sakimura, \"JSON Web Token (JWT),\" RFC 7519, May 2015."),
    P("[7] IEEE, IEEE Std 830-1998, IEEE Recommended Practice for Software Requirements Specifications. New York, NY, USA: IEEE, 1998."),
    P("[8] The Bootstrap Authors, Bootstrap documentation. [Online]. Available: https://getbootstrap.com/docs/"),
    P("[9] PostgreSQL Global Development Group, PostgreSQL documentation. [Online]. Available: https://www.postgresql.org/docs/"),
    P("[10] Vite team, Vite documentation. [Online]. Available: https://vite.dev/"),
    H(1, "8. Appendices"),
    H(2, "Appendix A. Demonstration accounts"),
    T(
        "Demonstration accounts",
        ["Role", "Email", "Password", "Page"],
        [
            ["Administrator", "admin@ars.edu", "Admin123!", "/admin-login"],
            ["Teacher", "teacher@ars.edu", "Teacher123!", "/login"],
            ["Student", "student@ars.edu", "Student123!", "/login"],
        ],
    ),
    P("The seeded class is named BSCS Final Year and is owned by the teacher account. It includes an assignment due in about twenty hours, a quiz, an announcement, and a course material. These records are examination data."),
    H(2, "Appendix B. Where the submission files are"),
    P("The USB folder holds FYDP-II_Final_Report.pdf, README.md, Database/db.sqlite3, and SourceCode. The README is the seven-section run file required by the department notice. This report is the narrative. The Software Requirements Specification, the allocation form, and the progress report sit beside it in the submission folder."),
    H(1, "9. Glossary"),
    P("Join code. A six-character string of uppercase letters and digits that enrols a student in a class once."),
    P("Student assignment. The personal row created for one student when an assignment is published."),
    P("Priority. High, medium, or low, chosen by the student who owns the row."),
    P("Severity. The reminder level: low, medium, high, or overdue."),
    P("Estimate. The hour figure from Equation (1), or the teacher's suggested hours when those were entered."),
    P("Fan-out. The creation of one student row for every student enrolled at the moment an assignment is published."),
    H(1, "10. Implementation and deployment plan"),
    T(
        "Table 8. Implementation milestones",
        ["Milestone", "Task", "Period", "Depends on", "Status"],
        [
            ["Requirements", "SRS, allocation, reminder rules", "FYDP-I", "None", "Completed"],
            ["Design", "Architecture, data, Equation (1)", "FYDP-I", "Requirements", "Completed"],
            ["Core build", "Accounts, classes, assignments, reminders", "FYDP-II", "Design", "Completed"],
            ["Class tools", "Quizzes, gradebook, forum, materials, admin", "FYDP-II", "Core build", "Completed"],
            ["Testing", "23 automated tests and the written catalogue", "18 Oct 2026", "Class tools", "Completed"],
            ["Submission", "Report, USB, database, README", "19 Oct 2026", "Testing", "In progress"],
        ],
    ),
    P("The dates above are the two FYDP phases and the submission date. They are not a reconstructed diary of daily meetings. The group is responsible for each row. No separate DevOps role was staffed, because the submitted system runs as two local processes."),
    T(
        "Table 9. Deployment steps for the submitted copy",
        ["Phase", "Task", "Status"],
        [
            ["Preparation", "Install Python 3.12 and Node.js 22. Copy backend/.env.example to backend/.env.", "Documented"],
            ["Dependencies", "pip install -r requirements.txt and npm install.", "Documented"],
            ["Database", "Use the supplied db.sqlite3, or run migrate and seed_demo.", "File included"],
            ["Run", "python manage.py runserver and npm run dev. Open http://localhost:5173.", "Documented"],
            ["Reminders", "python manage.py run_reminders during the viva.", "Documented"],
            ["Optional server", "docker compose up --build for PostgreSQL, Redis, and Celery.", "Documented"],
            ["Rollback", "python manage.py backup_db writes a timestamped copy under backend/backups.", "Available"],
        ],
    ),
    H(1, "11. User guide"),
    H(2, "11.1 Purpose"),
    P("This guide tells a teacher, a student, and an examiner how to install ARS and how to use the demonstration accounts. The audience is a BS Computer Science examiner and the class users of the system."),
    H(2, "11.2 System requirements"),
    P("Windows 10 or 11, or Linux or macOS. Python 3.12. Node.js 22. About 1 GB of disk after the packages are installed. 4 GB of RAM, or 8 GB if Docker is used. A current Chrome, Edge, or Firefox. Docker Desktop is optional. Redis is not required for the demonstration."),
    H(2, "11.3 Installation"),
    P("Copy backend/.env.example to backend/.env and leave DATABASE_URL on sqlite:///db.sqlite3. From the project folder create a virtual environment with py -3.12 -m venv .venv and activate it. In backend run python -m pip install -r requirements.txt, then python manage.py migrate and python manage.py seed_demo. In frontend run npm install. If backend/db.sqlite3 is already on the USB, migrate and seed_demo can be repeated. The seed command resets the demonstration passwords."),
    H(2, "11.4 Operating instructions"),
    P("Start python manage.py runserver in one terminal and npm run dev in another. Open http://localhost:5173. Sign in as the student or the teacher. The administrator uses http://localhost:5173/admin-login. A teacher creates a class, copies the join code, and publishes an assignment. A student joins with the code, sets a priority, and uploads a file before the deadline. To show reminders, run python manage.py run_reminders from the backend folder and open Reminders."),
    H(2, "11.5 Interface overview"),
    P("After login the home page depends on the role. Students land on a dashboard of their rows, with filters and a countdown. Teachers land on a workload view. A class page holds sections, materials, assignments, quizzes, announcements, the forum, and grades. Reports show weekly or monthly charts. Profile edits the name, the password, and the mail switch. On a narrow window the sidebar stacks under the header."),
    H(2, "11.6 Troubleshooting"),
    P("If the interface cannot reach the API, confirm the Django process is on port 8000 and the Vite process is on port 5173. If registration says the number was not found, the official sheet could not be read or the number is absent. An administrator can still create the account. If password-reset mail does not arrive, EMAIL_HOST_PASSWORD is empty. Login and reminders still work. If a second reminder run appears to do nothing, that is the duplicate rule, not a fault. If a file is rejected, the deadline has passed."),
    H(2, "11.7 Maintenance"),
    P("Run python manage.py backup_db before a demonstration if the database has been changed. Do not commit backend/.env. The safe template is backend/.env.example. There is no in-app update button. A new copy of the project is installed by replacing the source and running migrate."),
]


def set_run_font(run, name, size, bold=False, italic=False):
    run.font.name = name
    run._element.rPr.rFonts.set(qn("w:eastAsia"), name)
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic
    run.font.color.rgb = RGBColor(0, 0, 0)


def add_text(paragraph, text, name="Times New Roman", size=12, bold=False, italic=False):
    run = paragraph.add_run(text)
    set_run_font(run, name, size, bold, italic)
    return run


def shade_header(cell):
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), "1A365D")
    shd.set(qn("w:val"), "clear")
    tcPr.append(shd)
    for p in cell.paragraphs:
        for r in p.runs:
            r.font.color.rgb = RGBColor(255, 255, 255)
            r.bold = True


def add_page_number(paragraph):
    run1 = paragraph.add_run()
    set_run_font(run1, "Times New Roman", 12)
    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = " PAGE "
    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")
    run1._r.append(fld_begin)
    run1._r.append(instr)
    run1._r.append(fld_end)


def build_docx(path: Path, blocks=None, subtitle="Final Year Design Project II", title=None):
    doc = Document()
    section = doc.sections[0]
    section.page_width = Cm(21.0)
    section.page_height = Cm(29.7)
    section.top_margin = Cm(2.54)
    section.bottom_margin = Cm(2.54)
    section.left_margin = Cm(3.18)
    section.right_margin = Cm(2.54)
    section.header_distance = Cm(1.25)
    section.footer_distance = Cm(1.25)

    header = section.header
    header.is_linked_to_previous = False
    doc_title = TITLE if title is None else title
    hp = header.paragraphs[0]
    hp.alignment = WD_ALIGN_PARAGRAPH.LEFT
    add_text(hp, doc_title, size=10)

    footer = section.footer
    footer.is_linked_to_previous = False
    fp = footer.paragraphs[0]
    fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    add_page_number(fp)

    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(12)
    normal.paragraph_format.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
    normal.paragraph_format.space_after = Pt(6)

    def body(text, *, center=False, bold=False, size=12, space_before=0, space_after=6, font="Times New Roman"):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER if center else WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
        p.paragraph_format.space_before = Pt(space_before)
        p.paragraph_format.space_after = Pt(space_after)
        add_text(p, text, font, size, bold)
        return p

    def heading(text, level):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_before = Pt(12)
        p.paragraph_format.space_after = Pt(6)
        p.paragraph_format.line_spacing = 1.15
        size = {1: 16, 2: 14, 3: 12}[level]
        font = "Arial" if level < 3 else "Times New Roman"
        add_text(p, text, font, size, True)
        return p

    # Cover
    for _ in range(2):
        doc.add_paragraph()
    body("UNIVERSITY OF SOUTHERN PUNJAB", center=True, bold=True, size=16, font="Times New Roman")
    body("Department of Computer Science", center=True, size=14)
    body("BS Computer Science", center=True, size=14)
    body(subtitle, center=True, size=14)
    doc.add_paragraph()
    body(doc_title, center=True, bold=True, size=22)
    body("A web application for class deadlines, student priority, and colour-coded reminders", center=True, size=12)
    doc.add_paragraph()
    body("Submitted by", center=True, size=12)
    for name in STUDENTS:
        body(name, center=True, bold=True, size=14)
        body("Registration number: ____________________", center=True, size=12)
    doc.add_paragraph()
    body("Supervisor", center=True, size=12)
    body("________________________________", center=True, size=14)
    doc.add_paragraph()
    body("DEPARTMENT OF COMPUTER SCIENCE", center=True, bold=True, size=14)
    body("UNIVERSITY OF SOUTHERN PUNJAB", center=True, bold=True, size=14)
    body("18 October 2026", center=True, size=14)
    body("Submission deadline: 19 October 2026", center=True, size=12)
    doc.add_page_break()

    started = False
    blocks = BLOCKS if blocks is None else blocks
    for block in blocks:
        kind = block[0]
        if kind == "cover":
            continue
        if kind == "h":
            if block[1] == 1 and started:
                doc.add_page_break()
            started = True
            heading(block[2], block[1])
        elif kind == "p":
            body(block[1])
        elif kind == "b":
            p = doc.add_paragraph(style=None)
            p.paragraph_format.left_indent = Cm(1)
            p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
            add_text(p, "•  " + block[1])
        elif kind == "c":
            for line in block[1].split("\n"):
                p = doc.add_paragraph()
                p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
                add_text(p, line)
        elif kind == "t":
            caption, headers, rows = block[1], block[2], block[3]
            cap = doc.add_paragraph()
            cap.paragraph_format.space_before = Pt(8)
            add_text(cap, caption, size=10, bold=True)
            table = doc.add_table(rows=1 + len(rows), cols=len(headers))
            table.style = "Table Grid"
            for i, h in enumerate(headers):
                cell = table.rows[0].cells[i]
                cell.text = ""
                p = cell.paragraphs[0]
                add_text(p, h, size=10, bold=True)
                shade_header(cell)
            for r, row in enumerate(rows, start=1):
                for c, value in enumerate(row):
                    cell = table.rows[r].cells[c]
                    cell.text = ""
                    add_text(cell.paragraphs[0], value, size=10)
            doc.add_paragraph()

    path.parent.mkdir(parents=True, exist_ok=True)
    doc.save(path)


def xml(text):
    return (
        text.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
    )


def build_pdf(path: Path, blocks=None, subtitle="BS Computer Science  -  Final Year Design Project II", title=None):
    styles = {
        "h1": ParagraphStyle("h1", fontName="Times-Bold", fontSize=16, leading=20, textColor=colors.HexColor("#1a365d"), spaceBefore=8, spaceAfter=8),
        "h2": ParagraphStyle("h2", fontName="Times-Bold", fontSize=13, leading=16, textColor=colors.HexColor("#1a365d"), spaceBefore=8, spaceAfter=4),
        "body": ParagraphStyle("body", fontName="Times-Roman", fontSize=12, leading=18, alignment=TA_JUSTIFY, spaceAfter=8),
        "cover": ParagraphStyle("cover", fontName="Times-Bold", fontSize=16, leading=20, alignment=TA_CENTER, textColor=colors.HexColor("#1a365d"), spaceAfter=6),
        "cover2": ParagraphStyle("cover2", fontName="Times-Roman", fontSize=12, leading=16, alignment=TA_CENTER, spaceAfter=3),
        "cell": ParagraphStyle("cell", fontName="Times-Roman", fontSize=8, leading=10),
        "cellh": ParagraphStyle("cellh", fontName="Times-Bold", fontSize=8, leading=10, textColor=colors.white),
        "cap": ParagraphStyle("cap", fontName="Times-Bold", fontSize=10, leading=12, spaceBefore=6, spaceAfter=3),
    }
    story = [Spacer(1, 1.2 * inch)]
    for line, style in [
        ("UNIVERSITY OF SOUTHERN PUNJAB", "cover"),
        ("Department of Computer Science", "cover2"),
        (subtitle, "cover2"),
        (TITLE if title is None else title, "cover"),
        ("Submitted by", "cover2"),
        *[(n, "cover") for n in STUDENTS],
        ("Supervisor: ______________________________", "cover2"),
        ("18 October 2026", "cover2"),
        ("Submission deadline: 19 October 2026", "cover2"),
    ]:
        story.append(Paragraph(xml(line), styles[style]))
    story.append(PageBreak())

    blocks = BLOCKS if blocks is None else blocks
    for block in blocks:
        kind = block[0]
        if kind == "cover":
            continue
        if kind == "h":
            if block[1] == 1:
                story.append(PageBreak())
            story.append(Paragraph(xml(block[2]), styles["h1"] if block[1] == 1 else styles["h2"]))
        elif kind == "p":
            story.append(Paragraph(xml(block[1]), styles["body"]))
        elif kind == "b":
            story.append(Paragraph("•  " + xml(block[1]), styles["body"]))
        elif kind == "c":
            story.append(Preformatted(block[1], ParagraphStyle("pre", fontName="Times-Roman", fontSize=11, leading=16)))
        elif kind == "t":
            caption, headers, rows = block[1], block[2], block[3]
            story.append(Paragraph(xml(caption), styles["cap"]))
            data = [[Paragraph(xml(h), styles["cellh"]) for h in headers]]
            for row in rows:
                data.append([Paragraph(xml(c), styles["cell"]) for c in row])
            width = A4[0] - 2 * 0.85 * inch
            table = Table(data, colWidths=[width / len(headers)] * len(headers), repeatRows=1)
            table.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1a365d")),
                ("GRID", (0, 0), (-1, -1), 0.3, colors.HexColor("#cbd5e0")),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 3),
                ("RIGHTPADDING", (0, 0), (-1, -1), 3),
                ("TOPPADDING", (0, 0), (-1, -1), 3),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f4f7fb")]),
            ]))
            story.append(table)
            story.append(Spacer(1, 8))

    def draw(canvas, doc):
        canvas.saveState()
        if doc.page > 1:
            canvas.setFont("Times-Roman", 9)
            canvas.setFillColor(colors.HexColor("#1a365d"))
            canvas.drawString(0.85 * inch, A4[1] - 0.55 * inch, TITLE if title is None else title)
            canvas.line(0.85 * inch, A4[1] - 0.65 * inch, A4[0] - 0.85 * inch, A4[1] - 0.65 * inch)
        canvas.setFont("Times-Roman", 11)
        canvas.setFillColor(colors.black)
        canvas.drawCentredString(A4[0] / 2, 0.5 * inch, str(doc.page))
        canvas.restoreState()

    doc = SimpleDocTemplate(
        str(path),
        pagesize=A4,
        leftMargin=0.85 * inch,
        rightMargin=0.85 * inch,
        topMargin=0.85 * inch,
        bottomMargin=0.75 * inch,
        title=TITLE if title is None else title,
        author=", ".join(STUDENTS),
    )
    doc.build(story, onFirstPage=draw, onLaterPages=draw)


def main():
    docx_path = OUT / "ARS_FYDP_Final_Report.docx"
    pdf_path = OUT / "ARS_FYDP_Final_Report.pdf"
    build_docx(docx_path)
    build_pdf(pdf_path)
    print(docx_path)
    print(pdf_path)


if __name__ == "__main__":
    main()
