"""Narrative for the Assignment Reminder System (Assignify) FYDP-II report."""

from __future__ import annotations

from assignify_report_figures import (
    add_behaviour_diagrams,
    add_canvas_diagrams,
    add_classroom_diagrams,
    add_data_diagrams,
    add_moodle_diagrams,
    add_refined_use_cases,
    add_structure_diagrams,
    add_wireframes,
)


def build_story_blocks():
    b = []

    def h1(text):
        b.append(("h1", text))

    def h2(text):
        b.append(("h2", text))

    def p(text):
        b.append(("p", text))

    def c(text):
        b.append(("c", text))

    def bullet(text):
        b.append(("b", text))

    def table(caption, headers, rows):
        b.append(("t", caption, headers, rows))

    def img(filename, caption):
        b.append(("img", filename, caption))

    def rich(text):
        b.append(("rich", text))

    # Cover, inner title page, then roman-numbered front matter.
    b.append(("cover_page",))

    h1("Authors Declaration")
    p("We jointly present this report on the Assignment Reminder System, implemented as Assignify. We acknowledge the sources, software dependencies and reference material used in the report. Our account distinguishes implemented functionality from proposed requirements, and it records the execution checks that support the description of the running system.")
    p("We accept joint responsibility for reviewing the technical content, references and institutional submission requirements before signing and submitting the report. The sources we used are listed in the references. We have not presented another group's product as our own. This is a true copy of the report prepared for the FYDP-II submission. We understand that the department may keep a printed copy and an electronic copy.")
    rich("<b>Aqsa Malik</b>")
    p("BSCS-023R22P-32")
    p("Signature ____________________    Date ____________________")
    rich("<b>Rida Zahra</b>")
    p("BSCS-023A22-2")
    p("Signature ____________________    Date ____________________")

    h1("Abstract")
    p("Students miss assignment deadlines when pending work is scattered across chat groups and course sites that show a date but not which task is urgent or how long it is likely to take. The Assignment Reminder System, shown in the interface as Assignify, is a web application for a university class. A teacher creates a class and shares a six-character join code. Each enrolled student receives a personal row for every published assignment. That row carries a priority of high, medium, or low, a rule-based estimate of hours, and a colour-coded reminder. Work due within 24 hours is high severity and is shown in red. Work due within three days is medium severity and is shown in yellow. Work due within seven days is low severity and is shown in green. High priority raises that severity by one step. The same reminder is not stored twice. After the deadline, unfinished work becomes overdue and a late file upload is rejected.")
    p("The system also supports timed quizzes, a weighted gradebook, announcements, a class forum, course materials, and administration of users, departments, and subjects. Students and teachers register against an official registration list. Five failed logins lock an account for fifteen minutes. Passwords are stored as PBKDF2 hashes. The interface is React with Bootstrap. The API is Django and Django REST Framework, authenticated with a JSON Web Token that lasts 24 hours. The submitted database is a SQLite file that can be copied on a USB drive. The same models run on PostgreSQL when Docker Compose is used. The distinguishing result is not a learned model. It is a reminder rule an examiner can recompute from the clock, the deadline, and the priority.")
    rich("<b><i>Keywords:</i></b> <i>assignment reminder, student priority, time estimate, class join code, Django, Assignify.</i>")

    h1("Acknowledgements")
    p("We express our gratitude to Allah for the opportunity and strength to pursue our studies and complete this project report.")
    p("We thank our supervisor, Sir Qasim Niaz, and the Department of Computer Science and IT at the University of Southern Punjab, Multan, for the academic guidance associated with our final year project.")
    p("We are grateful to our families, teachers and colleagues for their encouragement. We recognize the contribution of each member of our project team: Aqsa Malik and Rida Zahra. Our report presents the project as our joint work and acknowledges the documentation and software resources used to explain its implementation.")
    p("The Software Requirements Specification compared Moodle, Canvas, and Google Classroom before stating the proposed system. That comparison shaped the scope of Assignify. The implementation then kept the features that could be demonstrated on a laboratory computer and recorded, in this report, where the running system is narrower or wider than the original specification.")

    h1("Copyright statement")
    p("This final report, Assignment Reminder System (Assignify), is submitted to the Department of Computer Science and IT at the University of Southern Punjab as part of Final Year Design Project II. The authors retain the academic authorship of the text. The department may keep a printed copy and an electronic copy for examination, record, and library use. The open-source frameworks named in the references remain under their own licences. The reminder rule, the time-estimate rule, the class workspace, and the writing of this report are the project work.")
    p("The running application shows the short name Assignify in the sidebar. The formal project title, used on the cover and in the Software Requirements Specification, is Assignment Reminder System. Both names refer to the same system.")

    h1("Approval")
    p("This report is submitted for examination as the FYDP-II final report of the Assignment Reminder System. The supervisor's approval is recorded on the printed copy.")
    p("Supervisor name: Sir Qasim Niaz")
    p("Signature: ______________________________    Date: ________________")
    p("Head of Department / Examiner: ______________________________    Date: ________________")

    b.append(("toc",))
    b.append(("lof",))
    b.append(("lot",))

    h1("List of Abbreviations")
    table(
        "Abbreviations used in this report",
        ["Abbreviation", "Meaning"],
        [
            ["API", "Application programming interface"],
            ["ARS", "Assignment Reminder System"],
            ["DFD", "Data flow diagram"],
            ["ERD", "Entity relationship diagram"],
            ["FYDP", "Final Year Design Project"],
            ["JWT", "JSON Web Token"],
            ["LMS", "Learning management system"],
            ["NFR", "Non-functional requirement"],
            ["ORM", "Object-relational mapper"],
            ["REST", "Representational State Transfer"],
            ["SMTP", "Simple Mail Transfer Protocol"],
            ["SRS", "Software Requirements Specification"],
            ["UI", "User interface"],
            ["UML", "Unified Modeling Language"],
        ],
    )

    b.append(("body",))

    # ===================== 1 =====================
    h1("1. Introduction")
    p("This chapter states why the Assignment Reminder System was built, what the running system is required to do, and where the work stops. The sections move from the background to the problem, the objectives, the scope, the significance, and the arrangement of the rest of the report.")
    h2("1.1 Background")
    p("A university class still depends on deadlines. The teacher sets a date, attaches a description, and expects a file. The student has to notice that date among other subjects, decide what to do first, and hand the work in on time. A learning site stores the date and the upload. It does not, by itself, tell the student that one task is due tonight, that another can wait a week, or that the description is long enough to need several hours. Assignify makes that judgement part of the software.")
    p("The FYDP-I specification studied three existing systems before proposing this one. Moodle is a full learning-management system with courses, assignments, quizzes, forums, and a gradebook. Canvas is a commercial learning platform with the same broad scope. Google Classroom is lighter: a teacher shares a class code and students see coursework with a due date. All three can say that work is late. None of them centres the product on a personal priority that changes reminder severity, or on a published estimate of hours that a student can adjust. That gap is the reason for this project.")
    p("The sidebar of the running application reads Assignify, with the subtitle Assignment Reminder System. The formal name in the specification and on the cover of this report is Assignment Reminder System. The report uses Assignify when it means the built product, and it uses the longer name when it means the project as specified.")
    p("The work sits in the BS Computer Science final-year sequence at the University of Southern Punjab. FYDP-I produced the Software Requirements Specification, including the comparison of Moodle, Canvas, and Google Classroom, the proposed modules, the functional and non-functional requirements, and the wireframes for login, the student dashboard, the teacher dashboard, assignment creation, assignment detail, reminders, and reports. FYDP-II built that specification into a system that runs on a laboratory computer and wrote this report around the result.")

    h2("1.2 Problem statement")
    p("Students miss or rush assignments when pending work is not ordered by urgency and effort. Teachers then answer the same question about what is due, and they have no single class boundary if the work was announced in a chat group. A full campus platform solves membership and uploads, but it is heavy to deploy for one project, and it still leaves urgency as a plain date. The problem addressed here is to provide a class workspace in which each student has a personal assignment row, the row carries a priority and an estimated duration, and the system raises a reminder whose severity matches the time remaining and the priority, while accepting a submission only before the deadline.")
    p("The problem is practical rather than theoretical. An examiner should be able to copy one database file, start two processes, sign in, and recompute a reminder from the clock. The problem is also bounded. The system is not required to replace a campus learning-management system, to send SMS, or to train a model of how long a student takes.")

    h2("1.3 Objectives")
    p("The objectives below are the objectives of the built system. They follow the Software Requirements Specification and record the decisions made while the system was implemented.")
    bullet("Provide registration and login bound to an official registration number, with passwords stored as hashes and a lockout after five failed attempts.")
    bullet("Separate the student, teacher, and administrator roles, and check the role on the server for every protected request.")
    bullet("Let a teacher create a class and let a student join once by a six-character code.")
    bullet("Publish an assignment to every enrolled student, with a title, a description, a deadline, and up to five attachments.")
    bullet("Keep a priority of high, medium, or low on each student row, and show high-priority work first.")
    bullet("Estimate hours with a fixed rule, allow the teacher to set a suggested time, and allow the student to adjust the estimate.")
    bullet("Generate de-duplicated, colour-coded reminders and mark overdue work when the deadline passes.")
    bullet("Reject a file upload after the deadline, and accept only PDF files.")
    bullet("Add quizzes, a weighted gradebook, announcements, a forum, and course materials so a class can be taught inside the system.")
    bullet("Provide weekly and monthly charts, and a PDF download of the analytics report.")
    bullet("Document how to run the system from a SQLite file on another computer, and support PostgreSQL under Docker as the server option.")

    h2("1.4 Scope")
    p("The system includes the objectives above. A student sees a dashboard, classes, assignments, reminders, reports, and a profile. A teacher sees a workload dashboard and can publish assignments, quizzes, materials, and announcements, and can open the gradebook. An administrator manages users, departments, and subjects. The class page holds sections, materials, assignments, quizzes, announcements, the forum, and grades.")
    p("The Software Requirements Specification excluded a full learning-management system. It said the product would not include live communication or general content delivery, while allowing later integration. The implementation kept that boundary for live voice and video, SMS, native mobile applications, and connectors that pull courses from Moodle or Canvas. It did add the class tools a demonstration needs: materials, a forum, announcements, and quizzes. Those tools support the class. They are not a second Moodle.")
    p("Email is used for password reset and for announcement mail only when an SMTP password is configured. In-app reminders do not depend on email. The specification also named SMS and browser push through Firebase. Those channels are not in the running system. Reminders appear in the Reminders screen, with a red, yellow, or green severity. That is a deliberate narrowing, recorded here so the report matches the software an examiner will see.")
    p("The time estimate is a fixed rule, not a trained model. A learned estimate would need a dataset this project does not have, and it would be harder to defend in a viva than a formula the examiner can recompute. The specification asked the system to suggest a completion time from complexity and workload. The implementation does that with word count, attachment count, and days remaining, unless the teacher has typed a suggested number of hours.")

    h2("1.5 Significance")
    p("The practical significance is a class that can be demonstrated on a laboratory computer from one database file and two processes. The database is SQLite. Copying backend/db.sqlite3 onto a USB drive, together with the source, is enough to carry the users, classes, assignments, and reminders to another PC. Python and Node packages are installed again on that PC. Redis is not required for the demonstration. Reminder generation can be run by hand.")
    p("The academic significance is the reminder policy. Severity is a function of hours remaining and of priority, and a second run in the same window adds nothing. That policy is small enough to test directly and specific enough that a general learning site does not already centre on it. The same is true of the hour estimate. Both rules are written in the source, covered by automated tests, and visible on the student dashboard.")

    h2("1.6 Report structure")
    p("Chapter 2 reviews Moodle, Canvas, and Google Classroom in the terms set by the specification, and it ends with the comparison that justified the proposed system. Chapter 3 describes the method: the modules, the technology that was actually used, and how the build proceeded. Chapter 4 records the requirements, the architecture, and the data design. Chapter 5 presents the running interface, including screenshots of the dashboards, and discusses what the tests showed. Chapter 6 concludes. References follow the conclusion. Appendix A through Appendix F then hold the operation notes, the data dictionary, the test evidence, the deployment and user guide, the source index, and the further design notes.")
    p("Where the specification and the implementation differ, the report says so in the chapter that owns the topic. The aim is that a reader can move from the FYDP-I handbook to this FYDP-II report without being told that a feature exists when the screen does not show it.")

    # ===================== 2 =====================
    h1("2. Literature review")
    p("This chapter reviews the three systems named in the Software Requirements Specification: Moodle, Canvas, and Google Classroom. Each review is followed by the drawings the specification used for that system. The chapter then states the gap those systems leave, which is the reason for Assignify.")
    h2("2.1 Purpose of the review")
    p("The specification opened with information engineering and then described three systems that already manage coursework. The purpose was not to reimplement those systems. The purpose was to see which features a class already expects, and which features they do not put at the centre. This chapter keeps that purpose. It summarises each system at the level needed to justify Assignify, and it does not claim access to vendor source code.")
    p("A learning-management system stores users, courses, resources, assignments, quizzes, and grades. The browser is a client. The server checks the role and returns the records that role may see. That shape is shared by Moodle, Canvas, Classroom, and Assignify. The difference is the size of the product and the rule used to decide that a task is urgent.")

    h2("2.2 Moodle")
    p("Moodle is an open-source learning-management system used by schools and universities. A site has courses. A course has activities. The assignment activity collects files, records a due date, and feeds the gradebook. The quiz activity presents questions and can score selected-response items. The forum activity stores posts. Teachers enrol students, or students enrol themselves when the course allows it. Administrators install the site, manage plugins, and take database backups.")
    p("The specification listed Moodle's scope as course delivery, assessment, and communication for an institution, not for a single reminder rule. The modules named there include user management, course management, assignment management, quiz and assessment, communication, grading, and reporting. Those modules are real Moodle capabilities. They also show why Moodle is a poor host for this project. An examiner who wants to change the reminder rule must learn Moodle's plugin system, and the database is a server database rather than a file the student can copy onto a USB drive.")
    p("Moodle does track deadlines and can mark work late. It can email notifications when the site is configured to do so. It does not give each student a personal priority that raises reminder severity, and it does not publish the word-and-attachment hour estimate used here. Progress reports exist, but they describe course completion more than a personal queue of urgent tasks. Assignify borrows the idea of an assignment, a quiz, a forum, and a gradebook. It does not borrow Moodle's plugin platform or its institutional course catalogue.")
    p("On security, Moodle authenticates users, stores passwords with a one-way hash, and checks permissions on the server. Those are the properties Assignify also needed. The specification's non-functional list for Moodle included performance, availability, usability, and maintainability. The same headings appear in Assignify's own non-functional requirements, scaled to a single class application rather than a campus cluster.")
    add_moodle_diagrams(p, img)

    h2("2.3 Canvas")
    p("Canvas, from Instructure, is a commercial learning-management system. A teacher works in a course. The course has modules, assignments, quizzes, discussions, and a gradebook. Students submit files. Teachers enter grades or use a rubric. SpeedGrader is the marking view. The institution hosts the site, or Instructure hosts it. Observers such as parents can be given a limited view. The calendar shows dated events across courses.")
    p("The specification described Canvas as broader than a reminder tool. Its modules cover users, courses, assignments, communication, grading, and analytics. Analytics in Canvas describe course activity for an institution. They are not a student chart of deadlines due this week against completed and overdue counts, which is what Assignify draws. Canvas can notify users. The notification is a general event, not a severity computed from hours remaining and a priority the class has set.")
    p("Canvas is also tied to an account and, in the usual deployment, to a vendor cloud. A final-year group cannot hand the examiner a Canvas database on a USB drive and ask them to change the reminder formula. That deployment fact matters as much as the feature list. Assignify keeps the course-like object, called a class, and replaces the hosted platform with a Django project.")
    p("The specification's functional requirements for Canvas included login, course enrolment, assignment submission, discussion, and grading. Assignify meets the same teaching loop inside one class: join, receive work, submit a PDF, discuss in the forum, and see a weighted result. It does not implement institutional single sign-on, a parent observer role, or a vendor analytics warehouse.")
    add_canvas_diagrams(p, img)

    h2("2.4 Google Classroom")
    p("Google Classroom is the closest product in spirit, because it is smaller than Moodle or Canvas. A teacher creates a class and shares a class code. A student joins with that code and sees a stream of coursework. Each piece of coursework has a title, instructions, and a due date. The student turns in a file stored in Google Drive. The teacher returns a grade. Announcements appear in the stream. Materials can be posted for the class.")
    p("The class code is the idea Assignify kept. The running system generates a six-character code when a class is saved. A student types the code once. A second join does not create a second enrolment. The specification praised this simplicity and then rejected the rest of the binding. Classroom requires a Google account. The files live in Drive. The calendar is Google's calendar. An examiner cannot copy that database onto a USB drive, and a student project cannot change Classroom's notification rule.")
    p("Classroom shows a due date and can show that work is missing or late. It does not sort the student's own list by a priority that changes colour, and it does not print an estimated number of hours beside the countdown. The student dashboard in Assignify does both. The class page still feels familiar to someone who has used Classroom: one class, a code, materials, assignments, and a list of enrolled students.")
    add_classroom_diagrams(p, img)

    h2("2.5 Gap analysis")
    p("The three systems agree on a teaching loop. Someone creates coursework. Someone else submits it. A grade is stored. A date decides whether the work is late. They disagree on weight. Moodle and Canvas are platforms. Classroom is a lightweight class, but it is not portable. None of the three makes personal priority and a recomputable hour estimate the centre of the product.")
    p("The specification marked that gap with a comparison table. Features that all four approaches share received a single mark. Features that only the proposed system was meant to emphasise received a double mark. Those emphasised features were priority-based sorting, urgency-based reminders, severity levels, countdown alerts, time-estimation suggestions, workload support, real-time assignment monitoring, and a focus on assignment management rather than a general campus platform. Table 2 restates that comparison in the words of this report. The double mark in the specification is written here as \"centre\" for Assignify and \"not the centre\" for the other three, so the table stays readable in print.")
    table(
        "Comparison of class tools, following the SRS comparison",
        ["Feature", "Moodle", "Canvas", "Classroom", "Assignify"],
        [
            ["Registration and login", "Yes", "Yes", "Yes", "Yes"],
            ["Role-based access", "Yes", "Yes", "Yes", "Yes"],
            ["Create and edit assignments", "Yes", "Yes", "Yes", "Yes"],
            ["File submission", "Yes", "Yes", "Yes", "Yes, PDF only"],
            ["Grading", "Yes", "Yes", "Yes", "Yes"],
            ["Deadline tracking", "Yes", "Yes", "Yes", "Yes"],
            ["Overdue indication", "Yes", "Yes", "Yes", "Yes"],
            ["Priority sorting", "Not the centre", "Not the centre", "Not the centre", "Centre"],
            ["Severity from time left", "Not the centre", "Not the centre", "Not the centre", "Centre"],
            ["Countdown on the row", "Not the centre", "Not the centre", "Not the centre", "Centre"],
            ["Hour estimate", "Not the centre", "Not the centre", "Not the centre", "Centre"],
            ["Weekly and monthly charts", "Yes", "Yes", "Limited", "Yes"],
            ["Runs from a copied database file", "No", "No", "No", "Yes"],
        ],
    )
    p("Two cells in that table need a careful reading. The specification marked learning-management integration as present for the proposed system. The running Assignify does not import courses from Moodle, Canvas, or Classroom. The modular API would allow a later connector. The submitted project does not include one, because a connector would hide the reminder rule behind another product's data. The specification also marked automatic daily database backup as a functional requirement of the database module. The implementation provides a backup command that copies the SQLite file, and the whole database is small enough to copy by hand. It does not run an unattended daily job unless the operator schedules one. Both points are scope decisions, not silent omissions.")

    h2("2.6 What was taken from the literature")
    p("From Moodle and Canvas, the project took the teaching objects that a class demonstration needs: assignment, quiz, forum, announcement, material, and a grade that can be weighted. From Classroom, it took the join code and the decision to stay small. From the REST literature, it took the rule that the browser sends a request and the server returns a representation, rather than rendering every page on the server. From token practice, it took a signed access token so the API does not keep a server session for every click.")
    p("What the project did not take is as important. It did not take a plugin architecture, a cloud file store, an SMS gateway, or a machine-learning estimate. Those choices keep the viva on the rule the group wrote.")

    # ===================== 3 =====================
    h1("3. Methodology")
    p("This chapter records how the system was designed and built. It starts from the modules and wireframes in the specification, notes where the implementation differs from that specification, and then names the technology, the order of the work, and the way the result was tested.")
    h2("3.1 Project design")
    p("The design started from the ten modules in the specification and from the wireframes for login, the two dashboards, assignment creation, assignment detail, reminders, and reports. Each module became a Django app or a part of an app, and each wireframe became a React route. The design was then adjusted where a demonstration needed an object the wireframe did not draw, such as the administrator, the department, and the subject.")
    p("The specification named two roles, student and teacher. The implementation adds an administrator. The administrator is not a teacher with a different label. An administrator signs in on a separate page, manages users, and maintains departments and subjects. A student cannot open that area, and a person cannot register themselves as an administrator. The last active administrator cannot be removed, so the system cannot lock itself out of administration.")
    p("Registration does not accept an arbitrary role claim. The user enters a registration number. The system looks up an official sheet and returns the name and the role, or it rejects an unknown number. The user then sets a password. This binds the account to the institution's list, which is the property the specification asked for when it said registration must be secure, and it is stricter than a form that lets the visitor pick \"teacher\".")
    p("Priority and status were specified as student actions. The implementation gives those two fields to the teacher. A student may filter and sort by them, and may adjust the hour estimate, but a student request that tries to set priority or status is rejected. The reason is consistency. If every student could mark the same class task as low priority, the teacher's view of the class would no longer describe the work that was set. The dashboard still puts high-priority rows first, which preserves the specification's sorting rule. The actor changed. The visible behaviour on the student home page did not.")

    h2("3.2 Modules")
    p("The specification defined ten modules. This section says what each module does in the running system.")
    h2("3.2.1 User authentication")
    p("The authentication module registers a user, hashes the password with Django's PBKDF2 hasher, and issues a JSON Web Token on login. The access token lasts 24 hours. A refresh token can be exchanged for a new access token. The client stores the tokens in local storage and sends the access token on later requests as a Bearer header. A forgotten-password flow builds a reset link. The mail is sent only when SMTP is configured. Five wrong passwords set a lock that lasts fifteen minutes. The lock is cleared when the password is reset by an administrator or by a successful reset.")
    h2("3.2.2 Role-based access")
    p("After login the home page depends on the role. Students open the student dashboard. Teachers open the teacher dashboard. Administrators open the users screen. The React routes refuse the wrong role, and the API refuses it again. A student who calls the teacher assignment endpoint receives an error. A teacher who is not an administrator cannot list every user. This matches the specification's rule that the role is checked on the server, not only hidden in the menu.")
    h2("3.2.3 Assignment management")
    p("A teacher creates an assignment with a title, a description, a deadline, an optional suggested number of hours, a maximum score, and file attachments. The class must already exist, and the assignment is offered to every current enrolment as a student row. The teacher may edit or delete an assignment they created. A change log records created, updated, and deleted events with the title and the user. At most five attachments are accepted. Student submissions are PDF files. A submission after the deadline is stored as nothing: the API returns an error and writes no file.")
    h2("3.2.4 Priority")
    p("Each student row has a priority of high, medium, or low. The default is medium. The teacher sets the priority. The student dashboard offers a filter for all priorities or for one level, and it states that high-priority work stays at the top. The assignments page adds filters for class, status, and deadline window, and it shows a month calendar so a due date can be seen beside the list.")
    h2("3.2.5 Reminders and notifications")
    p("The reminder module reads each open student row. If the deadline has passed, the row is marked overdue unless it is already submitted or completed, and no future reminder is created. If the deadline is inside seven days, a severity is chosen. Twenty-four hours or less is high. Three days or less is medium. Seven days or less is low. A high priority lifts low to medium and medium to high. A log row stops the same assignment and the same severity from being inserted again. The notification text names the assignment, the subject, the due time, the hours remaining, and the priority. The Reminders screen shows unread items, a mark-read control, and the colour rule in one line: red under 24 hours, yellow under three days, green under seven days.")
    h2("3.2.6 Time estimation")
    p("If the teacher has entered a suggested number of hours, that number is the estimate, with a floor of half an hour. Otherwise the estimate is the number of words in the description divided by 150, plus half an hour for each attachment, plus half an hour for each day until the deadline, counted at least as one day and at most as seven. The result is at least one hour. The student may store an adjusted figure. The effective hours are the student's figure when it exists, and the estimate otherwise. The dashboard prints the effective value beside the countdown.")
    h2("3.2.7 Dashboards")
    p("The student dashboard shows four counts: assignments, high priority, due within 24 hours, and overdue. Under the counts are the filters and the assignment cards. Each card shows the title, the subject, the class, the hours left, the estimate, the priority, and the status. The teacher dashboard is the workload view for the classes that teacher owns. Both pages are loaded from the API when the route opens. They are not a socket feed. \"Real time\" in the specification is met by loading current rows on each visit and by running reminder generation against the clock, not by a push channel.")
    h2("3.2.8 Reporting and analytics")
    p("Reports show a weekly or a monthly window. The student view counts total rows, completed rows, overdue rows, the completion rate, and quizzes taken. A line chart plots due, completed, and overdue across the window. A second chart groups work by subject. The same screen downloads a PDF of the current window. Teachers see the class-level picture for the work they set. The charts use Chart.js, which is the library named in the specification.")
    h2("3.2.9 Database")
    p("The database module is Django's ORM over SQLite for the submitted copy and over PostgreSQL when Docker Compose is used. The models are the same. Constraints prevent a second enrolment of the same student in the same class and a second student row for the same assignment. Passwords are hashes. Uploaded files live in a media folder, not inside the database; the database stores the path. A management command copies the SQLite file into a backups folder. Restoring means putting that file back and restarting the server.")
    h2("3.2.10 API")
    p("The communication module in the specification was the REST boundary: JSON over HTTP, a token on each protected call, and an error body with a status code when a call fails. That boundary exists. Local demonstration uses HTTP on port 8000 because the laboratory machine is not presenting a public certificate. The same views run behind HTTPS when a host terminates TLS. The browser never receives a password hash. It receives a token, and it sends that token back.")

    h2("3.3 Technology stack")
    p("The specification's tools table named HTML, CSS, JavaScript, Bootstrap, Django, Django REST Framework, MySQL or PostgreSQL, the Django ORM, JWT, password hashing, SMTP, Firebase Cloud Messaging, Chart.js, Figma, a diagram tool, Visual Studio Code, Git, Postman, and Docker or XAMPP. The built system follows that list where the tool is in the running code, and it replaces a named tool where the project made a different choice. Table 3 is the stack an examiner will actually find.")
    table(
        "Technology stack of the running system",
        ["Layer", "Choice in the SRS", "Choice in Assignify"],
        [
            ["Interface", "HTML, CSS, JavaScript, Bootstrap 5", "React 19, Vite, Bootstrap 5, React-Bootstrap"],
            ["Charts", "Chart.js", "Chart.js"],
            ["API", "Django and Django REST Framework", "Django 5.2 and Django REST Framework"],
            ["Auth", "JWT or Django Allauth", "Simple JWT, access token 24 hours"],
            ["Passwords", "Bcrypt or PBKDF2", "Django PBKDF2 hash"],
            ["Database", "MySQL or PostgreSQL", "SQLite file, or PostgreSQL 16 in Docker"],
            ["Mail", "SMTP", "SMTP when a password is set; otherwise skipped"],
            ["Push", "Firebase Cloud Messaging", "Not used; in-app reminders"],
            ["Jobs", "Not named", "Celery and Redis optional; a command runs reminders"],
            ["Containers", "Docker or XAMPP", "Docker Compose optional"],
            ["Tests", "Django tests, integration, acceptance", "Django test suite"],
        ],
    )
    p("React replaced a set of server-rendered pages because the dashboard filters, the calendar, and the charts are easier to keep in one client. The API is still the authority. Bootstrap 5 supplies the responsive grid, so the sidebar moves under the header on a narrow window, which is the responsive behaviour the specification required. Vite serves the client at port 5173 during development and proxies API and media requests to the Django process.")
    p("MySQL was listed as an option and was not used. SQLite is one file, which is the property the USB submission needs. PostgreSQL is the Docker option, with the same models, so the project still has a server database without asking the examiner to install MySQL. XAMPP was not required. Django's development server is the local web server. Gunicorn and nginx are the Docker web servers.")
    p("Diagrams in the specification were drawn outside the code, as use-case, activity, data-flow, architecture, and entity-relationship figures. This report does not redraw those figures as decorative images. Chapter 4 states the same structure in text and tables so the design can be checked against the source. The screenshots in Chapter 5 are the built screens that correspond to the wireframes.")

    h2("3.4 Implementation approach")
    p("Implementation followed the specification's order in spirit and the repository's order in practice. Accounts and roles came first, because nothing else can be demonstrated without a login. Classes, departments, and subjects came next, because an assignment belongs to a class and a class belongs to a subject. Assignments, estimates, submissions, and reminders came after that, because they are the project. Quizzes, the gradebook, materials, announcements, and the forum came last among features, because they complete the class without changing the reminder rule. Tests were added beside the rules rather than after a long untested stretch.")
    p("The seed command creates a demonstration administrator, teacher, and student, a department, a subject, a class, an assignment, a quiz, an announcement, and a material. Running the seed again resets the three demonstration passwords. It does not wipe a student who registered separately. That is why a copied database can be demonstrated either as it was saved, or refreshed if the examiner prefers the documented passwords.")
    p("The interface copy uses the short name Assignify and the university name on the unsigned screens. Signed-in screens share one shell: a dark sidebar, the role's links, and the signed-in name at the bottom. The student links are Dashboard, My classes, Assignments, Reminders, Reports, and Profile. Teacher and administrator links follow the same shell with the routes those roles may open.")

    h2("3.5 Testing approach")
    p("The specification named three techniques: unit tests of reminder logic, overdue detection, and priority rules; integration tests of the client, the API, and the database; and acceptance checks with student and teacher tasks. The automated suite is a Django test module that calls the HTTP API with the test client, so a single test often covers a function and the view together. The suite includes registration, lockout, role refusal, join codes, fan-out of an assignment to enrolled students, the hour estimate, overdue marking, severity windows, reminder de-duplication, late rejection, teacher ownership of priority, quiz auto-grading, announcement notification, gradebook weights, and material downloads.")
    p("Browser checks covered the screens in Chapter 5: login, the student dashboard, the assignments calendar, reminders, reports, the class list, the class page, and the administrator sign-in page. Those checks confirm that the API results appear as counts, badges, and charts, which a unit test does not photograph. A formal signed user-test form is not attached. The acceptance argument is the automated suite plus the screens an examiner can click.")

    # ===================== 4 =====================
    h1("4. System design")
    p("This chapter is the design of the system that runs. It maps each requirement onto the code, states the reminder rule and the hour estimate, and then shows the architecture, the data, the use cases, and the screens the specification drew.")
    h2("4.1 Design overview")
    p("Assignify is a single-page client and a JSON API. The client never opens the database. The API checks the token, checks the role, reads or writes rows, and returns JSON. Files are the exception: a submission or a material is uploaded as multipart form data and stored on disk, and a later download is an authenticated file response. This split matches the specification's architecture note that the browser and the server communicate through a REST API.")
    p("Three roles use one user table. The role column is student, teacher, or administrator. A Boolean marks staff for the administrator. The class belongs to one teacher, one subject, and, through the subject, one department. Enrolment is a pair of class and student. The assignment belongs to one class. The student assignment belongs to one assignment and one student. Notifications belong to one user and refer to one student assignment. That chain is the data design. Everything else hangs off it.")

    h2("4.2 Functional requirements and how they were met")
    p("The specification numbered twelve functional requirements. Table 4 maps each one to the running behaviour. The paragraphs after the table give the detail a traceability matrix cannot.")
    table(
        "Functional requirements from the SRS and the implementation",
        ["ID", "Requirement", "In Assignify"],
        [
            ["FR-01", "Register and log in with email and password", "Yes, after a registration-number lookup"],
            ["FR-02", "Open the dashboard for the role", "Yes, student, teacher, or administrator"],
            ["FR-03", "Teacher creates an assignment", "Yes, with title, description, deadline, files"],
            ["FR-04", "Teacher edits or deletes it", "Yes, with a change log"],
            ["FR-05", "Student sees title, subject, deadline, status", "Yes, on the dashboard and the list"],
            ["FR-06", "Priority high, medium, or low", "Yes; the teacher sets it"],
            ["FR-07", "Status assigned, in progress, completed, overdue", "Yes, plus submitted"],
            ["FR-08", "Reminders from time left and priority", "Yes, in-app"],
            ["FR-09", "Overdue when the deadline passes", "Yes, unless submitted or completed"],
            ["FR-10", "Deliver by browser, email, or push", "In-app; email only if SMTP is set"],
            ["FR-11", "Dashboards for student and teacher", "Yes, and an administrator screen"],
            ["FR-12", "Filter and sort by priority, deadline, subject, status", "Yes"],
        ],
    )
    p("FR-01 is stricter than a free registration form. The lookup prevents a visitor from inventing a teacher account. The password is never stored in clear text. Login returns tokens rather than a server session cookie, which is the session the specification described, implemented as a signed token with a 24-hour life. FR-02 sends each role to its own home. The administrator was added after the specification and uses a separate sign-in page so a student password cannot be tried against the user list by accident of navigation.")
    p("FR-03 and FR-04 are the teacher's assignment lifecycle. Create writes the assignment and one student row per enrolment, and it writes the estimate onto those rows. Edit updates the assignment and refreshes estimates that the student has not overridden. Delete writes a log line and then removes the assignment. The log survives because it stores the title as text, not only a foreign key. FR-05 is the student card: title, subject, class, deadline, status, priority, countdown, and estimate.")
    p("FR-06 and FR-07 are the row's two labels. Priority affects sort order and reminder severity. Status describes the work. The extra status, submitted, separates \"the file is in\" from \"the teacher has marked it completed\". Overdue is set by the clock, not by a student clicking a button. A student cannot set either field. That is the actor change recorded in Chapter 3. FR-12 still lets the student filter the list they see.")
    p("FR-08 and FR-09 are the reminder rule and the overdue rule. They are the centre of the project and are specified again, with numbers, in the next section. FR-10 is the requirement that was narrowed. The Reminders screen is the browser delivery. Email is available for reset and for announcements when SMTP is configured. SMS and Firebase push are not implemented. FR-11 is Chapter 5. The screenshots are the acceptance evidence for the dashboards.")

    h2("4.3 Reminder rule")
    p("Let the hours remaining be the deadline minus the current time, in hours. If that number is negative, the work is overdue when it is not submitted or completed, and no severity is returned. If the number is greater than 168, the work is outside the week and no reminder is stored. If the number is 24 or less, the base severity is high. If it is 72 or less, the base severity is medium. If it is 168 or less, the base severity is low. If the priority is high and the base severity is low, the stored severity is medium. If the priority is high and the base severity is medium, the stored severity is high. High priority does not create a severity above high.")
    p("A worked example fixes the arithmetic. Suppose the deadline is 20 hours away and the priority is high. Twenty hours is inside the first window, so the base severity is already high, and the priority does not change it. The notification is a high reminder, shown with a red edge. Suppose instead the deadline is 50 hours away and the priority is high. Fifty hours is inside three days but outside one day, so the base severity is medium, and high priority lifts it to high. Suppose the deadline is 100 hours away and the priority is low. One hundred hours is inside seven days and outside three, so the severity is low and stays low. Suppose the deadline is 200 hours away. No reminder is created. Suppose the same 20-hour reminder is generated again before the student reads it. The log already holds that assignment and that severity, so the second run adds no row.")
    p("The colour on the screen follows the severity, not a second calculation in the browser. Red means under 24 hours, yellow means under three days, and green means under seven days, after the priority lift has been applied. The student does not have to interpret the rule. The card already carries the colour.")

    h2("4.4 Time-estimate rule")
    p("Suppose a description has 300 words, two attachments, and four days remaining, and the teacher has not typed a suggested time. Words contribute 300 divided by 150, which is 2 hours. Attachments contribute 2 times 0.5, which is 1 hour. Days contribute 4 times 0.5, which is 2 hours. The sum is 5 hours. The floor of 1 hour does not apply because the sum is already larger. If the teacher types 6, the estimate is 6 and the formula is not used. If the student then stores 3.5, the effective hours shown on the card are 3.5, and a later edit of the assignment does not wipe that adjustment.")
    p("The formula is intentionally plain. One hundred and fifty words an hour is a reading-and-writing allowance, not a claim about a particular student. Half an hour an attachment allows for opening the file. The day term stops the estimate collapsing to a few minutes when the description is short and the deadline is soon, and the cap of seven days stops a distant deadline from inflating the estimate without limit. The teacher override exists because the specification allowed the teacher to set a suggested time, and a teacher knows when a short prompt still needs a long build.")

    h2("4.5 Non-functional requirements")
    p("The specification listed twelve non-functional requirements. They are restated here with the evidence the project can actually offer.")
    table(
        "Non-functional requirements from the SRS",
        ["ID", "Intent", "How it is addressed"],
        [
            ["NFR-01", "Passwords protected; access checked", "PBKDF2 hashes; JWT; role checks"],
            ["NFR-02", "Usable without training", "One sidebar, plain labels, filters"],
            ["NFR-03", "Dashboards load quickly", "Small SQLite file; one query per screen"],
            ["NFR-04", "Available when the class needs it", "Local processes; no vendor cloud"],
            ["NFR-05", "Backup and recovery", "SQLite copy command; USB copy"],
            ["NFR-06", "Desktop, tablet, and phone layout", "Bootstrap; sidebar stacks when narrow"],
            ["NFR-07", "Chrome, Firefox, and Edge", "Standard React build"],
            ["NFR-08", "More users without a rewrite", "Same models on PostgreSQL"],
            ["NFR-09", "No duplicate rows", "Unique enrolment and student-assignment pairs"],
            ["NFR-10", "Reminders without a long delay", "Command or optional scheduled job"],
            ["NFR-11", "Modular code", "One Django app per area"],
            ["NFR-12", "Windows, Linux, and macOS", "Python, Node, and a SQLite file"],
        ],
    )
    p("NFR-01 is hashing, not reversible encryption. A hash cannot be opened to recover the password. Login checks the candidate against the hash. That is the standard the specification's tools table also allowed when it named PBKDF2. NFR-04 does not mean a hosted service with a status page. It means the class can run the system whenever the laboratory computer is on, including from a copied folder, without waiting for a vendor. NFR-08 does not claim a measured thousand-user benchmark. It claims that the schema does not have to be rewritten to move from the file database to PostgreSQL. NFR-10 depends on someone running reminder generation, or on Celery beat when Docker is used. The delay is the interval between runs, which the operator chooses.")

    h2("4.6 Architecture")
    p("The browser loads the React application from the Vite server in development, or from the built files behind nginx in Docker. API calls that start with /api are proxied to Django. Media calls that start with /media are proxied the same way. Django authenticates the token, selects the view, and uses the ORM. SQLite or PostgreSQL stores the rows. The media directory stores files. An optional Redis broker and a Celery worker run reminder generation on a timer. Without them, the operator runs the reminder command.")
    p("The request path for a student opening the dashboard is short. The client reads the access token, calls the student assignment list, and renders cards. The server filters rows to that student, computes hours remaining, and returns JSON. No second service is required. The request path for a submission is the same until the body, which is multipart. The server rejects a non-PDF and rejects a late clock, then writes a submission row and a file row.")
    p("Failure stays visible. An unknown registration number returns an error before an account exists. A locked account returns an error instead of a token. A student calling an administrator route receives a forbidden response. A late upload receives a bad-request response and an empty database change. The client shows the error near the form rather than navigating away.")
    add_structure_diagrams(p, img)

    h2("4.7 Data design")
    p("The user stores the email, the name, the role, the registration number, the password hash, the lockout fields, and an optional avatar path. The department stores a name, a code, and a description. The subject stores a name, a code, and a department. The class stores a name, a subject, a department, a category, a join code, a teacher, start and end dates, an assignment weight, a quiz weight, and an archived flag. The default weights are 60 for assignments and 40 for quizzes, which is what the class page shows as schedule and weights. A section stores a title and a week label under a class. Enrolment stores the class and the student, uniquely.")
    p("The assignment stores the class, the title, the description, the deadline, the teacher's suggested hours, the maximum score, a late-allowed flag on the model, the author, and timestamps. The submission path used by students does not consult that flag to permit late files: the view rejects any upload after the deadline. Attachments store the file path, the original name, and the size. The change log stores the title, the user, the change type, and a detail string. The student row stores the assignment, the student, the priority, the status, the estimated hours, the adjusted hours, and the update time.")
    p("A submission stores the student row, the time, a late flag, a grade, feedback, and the grader. A submission file stores the path. A quiz stores the class, the title, the open and close times, and the duration. Questions and choices hang off the quiz. An attempt stores the student, the score, and the answers. A notification stores the user, the severity, the title, the body, and the read time. A reminder log stores the student row and the severity so the next run can see the duplicate. An announcement, a forum topic, a forum post, and a direct message are separate tables. A material stores the class, the title, the file, and a download count. A grade comment can be attached to a gradebook row.")
    p("The gradebook combines assignment scores and quiz scores with the class weights. A class set to 60 and 40 reports a course result that is 60 percent of the assignment average and 40 percent of the quiz average. Empty parts are omitted rather than counted as zero, so a class with no quiz yet is not punished. The automated test of the weights checks this arithmetic.")
    add_data_diagrams(p, img)

    h2("4.8 Use cases")
    p("The student use cases are register, log in, join a class with a code, read the dashboard, filter assignments, open an assignment, adjust the hour estimate, submit a PDF before the deadline, read a reminder, mark it read, open reports, download the PDF report, read materials, take a quiz, and edit the profile password. The teacher use cases are the same login, create a class, copy the join code, create and edit an assignment, set priority and status on a student row, grade a submission, write a quiz, post an announcement, post a material, and open the gradebook. The administrator use cases are sign in on the administrator page, create or edit a user, maintain departments, and maintain subjects.")
    p("The main success scenario for the project, rather than for a single screen, is the one the reminder rule exists for. The teacher publishes an assignment due inside a day and marks the row high. The student opens the dashboard and sees the countdown, the red priority badge, and the estimate. Reminder generation writes one high notification. The student opens Reminders and sees the red card. The student submits a PDF. After the deadline, a second upload is rejected, and a row that was never submitted is overdue. That scenario is what Chapter 5 shows in pieces, and what the tests lock in.")
    add_behaviour_diagrams(p, img)
    add_refined_use_cases(h2, p, table)

    h2("4.9 Interface design")
    p("Unsigned screens are login, administrator login, registration, forgotten password, and reset. They share a split card: a teal panel with the university name and a short line about priority, estimates, and colour, and a white panel with the form. Signed-in screens share the sidebar shell. The student dashboard is four summary cards, filters, and a list. The assignments page adds deadline windows and a month calendar. Reminders are a list of cards with a coloured edge. Reports are summary cards and charts, with a weekly or monthly choice and a download button. The class page is a set of tabs: overview, materials, assignments, quizzes, forum, announcements, and grades. The overview shows the weights, the weekly sections, and the enrolled names.")
    p("The specification's wireframes match these screens in purpose even where the visual design was refined. Login is the split card rather than a bare form. The student dashboard is counts plus cards rather than a single table. The teacher creates an assignment on its own route. Assignment detail shows the countdown and the estimate. Reminders are a dedicated route, not only a badge, although the sidebar badge shows the unread count. Reports are charts, as the wireframe asked. Captions in Chapter 5 name the screen and the wireframe it corresponds to.")
    add_wireframes(p, img)

    # ===================== 5 =====================
    h1("5. Results and discussion")
    p("This chapter shows the system after it was built. The figures are screens from the laboratory copy. The discussion says what those screens confirm, and where the built behaviour is narrower or wider than the specification.")
    h2("5.1 The completed system")
    p("The system runs locally with the Django development server on port 8000 and the Vite development server on port 5173. The figures in this chapter were captured from that pair of processes, signed in as the seeded student unless the figure is an unsigned page. The seeded class is BSCS Final Year, in Software Engineering, under Computer Science. The seeded assignment used for the cards is titled SRS Implementation Demo. Counts on the cards depend on the database at the time of the capture. They show that the dashboard, the filters, and the charts are bound to live rows.")

    h2("5.2 Sign-in")
    img(
        "01-login.png",
        "Student and teacher sign-in, corresponding to the SRS login wireframe.",
    )
    p("The sign-in page is the first screen a user sees. The left panel states the university and the purpose: priority tracking, time estimates, and colour-coded reminders. The right panel asks for email and password. Forgot password and create account are on the same card, so a new student does not have to hunt for registration. Administrator sign-in is a separate link, which keeps the administrator form off the student path. A successful student login opens the student dashboard. A successful teacher login opens the teacher dashboard. A wrong password increments the failure count. The fifth failure locks the account.")
    img(
        "08-admin-login.png",
        "Administrator sign-in, separate from the student and teacher form.",
    )
    p("The administrator page uses the same split layout and a different heading, so it is obvious which door is in use. The link back to student and teacher sign-in is on the form. The administrator home is the users screen, from which departments and subjects are reached. This page is the implementation's addition to the two-role specification.")

    h2("5.3 Student dashboard")
    img(
        "02-student-dashboard.png",
        "Student dashboard with counts, filters, priority, and the hour estimate.",
    )
    p("The student dashboard is the home page after login and the screen the specification called WF-02. Four cards summarise the queue: how many assignments, how many are high priority, how many are due inside 24 hours, and how many are overdue. The filters under the cards are priority, status, and subject, which is FR-12. The assignment card shows the title, the subject and class, the hours left, the estimate, a high-priority badge, and the status. High-priority work is described in the line under the title, and the layout keeps that work at the top of the list. The sidebar shows Assignify, the long name, the navigation, an unread reminder count, and the signed-in student.")
    p("This screen is the result the project exists to show. A date alone would be a calendar. The card combines the date, the countdown, the priority, and the estimate in one place. The examiner can check the countdown against the clock and the estimate against the rule in Chapter 4.")

    h2("5.4 Assignments")
    img(
        "07-assignments.png",
        "Assignments page with deadline windows, filters, and the month calendar.",
    )
    p("The assignments page is the longer view of the same rows. Summary cards split the queue into overdue, due in 24 hours, due this week, and later. Filters add the class and the deadline window. The calendar marks the current month so a due date can be seen as a day, not only as a countdown. The card repeats the priority, the status, the hours left, the due timestamp, and the estimate. This is the specification's assignment-detail concern spread across a list: the student can find the task, see how soon it is, and open it.")

    h2("5.5 Reminders")
    img(
        "03-reminders.png",
        "Reminders screen with a high-severity notification and the colour rule.",
    )
    p("The reminders screen is the specification's notifications wireframe. The heading states the colour rule in the same words the code uses: red under 24 hours, yellow under three days, green under seven days. Each card has a coloured edge, a title, a sentence that names the assignment, the subject, the due time, the hours remaining, and the priority, and a control to mark the item read. Mark all read clears the unread badge in the sidebar. A high reminder for work inside a day is the red case. Generating reminders again does not add a second copy of that card.")
    p("The sentence on a stored notification is written when the reminder is generated. If the database is copied and opened later, the stored sentence still describes the moment of generation, while the dashboard countdown is computed when the page loads. That is why a demonstration should run reminder generation on the day of the viva if the examiner wants the sentence and the countdown to describe the same hour. The rule itself does not change.")

    h2("5.6 Reports")
    img(
        "04-reports.png",
        "Reports and analytics with weekly counts and the deadline chart.",
    )
    p("Reports are the specification's analytics wireframe. The student chooses weekly or monthly and may download a PDF. The cards show total assignments, completed, overdue, completion rate, and quizzes taken. The deadline chart plots due, completed, and overdue across the window. A second chart, below the fold on a short capture, groups work by subject. The chart is drawn from the same rows as the dashboard, so the two screens cannot disagree about how many tasks exist. The PDF uses the same window the page is showing.")

    h2("5.7 Classes")
    img(
        "05-classes.png",
        "Class list and the join-code field.",
    )
    p("My classes is the join-code screen. The student types the six-character code and joins once. The card shows the class name, the subject, the department, the enrolment count, and the assignment count. Opening the class shows the workspace rather than another product.")
    img(
        "06-class-detail.png",
        "Class overview with weights, weekly sections, and the enrolment list.",
    )
    p("The class overview states the grade weights, lists the weekly sections, and lists enrolled students. The tabs reach materials, assignments, quizzes, the forum, announcements, and grades. A student may leave the class. A teacher on the same page can add the objects those tabs hold. The weights shown here, 60 percent assignments and 40 percent quizzes, are the defaults stored on the class and used by the gradebook.")

    h2("5.8 Teacher and administrator results")
    p("The teacher home is a workload view of the classes that teacher owns, in the same shell as the student home. From a class, the teacher creates an assignment on a dedicated form: title, description, deadline, suggested hours, score, and attachments. The teacher sets priority and status on each student row, grades a PDF submission, and builds a quiz. Quiz questions can be scored automatically when they are multiple choice. Announcements can notify the class. Materials record a download count when a student fetches the file. The gradebook applies the weights from the class page.")
    p("The administrator result is the users screen and the department and subject screens. Creating a department and a subject gives a class a place in the catalogue. Creating a user is the fallback when the official sheet cannot be read. The administrator cannot be demoted if that would leave the system with no administrator. These screens complete the specification's user and database modules without putting catalogue maintenance on the teacher.")

    h2("5.9 Testing results")
    p("The automated suite lives with the account tests and calls the other apps through the API. Table 6 lists the behaviours the suite locks. A pass means the assertion held on the development database engine used by Django's test runner, which builds a fresh test database and does not modify the demonstration file.")
    table(
        "Automated behaviours covered by the test suite",
        ["Behaviour", "What the test checks"],
        [
            ["Sheet lookup", "Student and teacher rows are read from the official sheet"],
            ["Register and login", "A known number receives tokens"],
            ["Unknown number", "Registration is refused"],
            ["Duplicate number", "A second account is refused"],
            ["Lockout", "The fifth bad password locks the account"],
            ["Role refusal", "A student cannot create an assignment or list users"],
            ["Self-registration as admin", "The public form cannot grant administrator"],
            ["Join code", "One code enrols the student once"],
            ["Fan-out", "A new assignment creates a row and an estimate per student"],
            ["Teacher hours", "A suggested time replaces the formula"],
            ["Overdue", "A past deadline marks the row overdue"],
            ["Severity windows", "24 hours, 3 days, and 7 days map to high, medium, and low"],
            ["De-duplication", "A second reminder run adds nothing"],
            ["Late upload", "A PDF after the deadline is rejected"],
            ["Priority owner", "Only the teacher sets priority and status"],
            ["Student hours", "The student may store an adjusted estimate"],
            ["Quiz", "A multiple-choice attempt is scored"],
            ["Announcement", "Posting an announcement notifies the class"],
            ["Gradebook", "60/40 weights combine the two averages"],
            ["Material", "A download increments the counter"],
            ["Last administrator", "The last administrator cannot be removed"],
        ],
    )
    p("The suite does not replace a click-through of the interface. It does lock the rules that would be embarrassing to get wrong in a viva: the windows, the duplicate check, the late upload, the lockout, and the weights. Browser layout was reviewed against the wireframe list while the screenshots in this chapter were taken. Email delivery is not asserted, because the demonstration environment has an empty SMTP password. Login and reminders do not need that password.")

    h2("5.10 Discussion")
    p("The result matches the design that survived contact with the specification. The centre of the product is visible on the student dashboard and on the reminders screen, and it is recomputable from Chapter 4. The class tools around that centre are present and tested once each. The comparison in Chapter 2 still holds: Moodle, Canvas, and Classroom can record a due date, and Assignify can be copied as a file and can colour a task by time and priority.")
    p("The gaps are equally part of the result. SMS and push notifications were specified and were not built. Student-set priority was specified and was given to the teacher, with student control retained for the estimate and for filters. MySQL and Firebase were named and were not used. Daily unattended backup is a command, not a daemon. These are the right gaps to state in a viva, because each one has a reason and a place in the software where the reason can be seen.")
    p("What the project does not claim is a preference study. No class was asked to score Assignify against Classroom, and no accuracy figure is offered for the hour estimate, because the estimate is a rule rather than a prediction fitted to past students. The claim is narrower and stronger: given a deadline, a priority, and a description, the system produces the severity and the hours that the written rule requires, and it shows them.")

    h2("5.11 SRS wireframes and the built screens")
    p("The specification ended its design chapter with seven wireframes. Login and registration became the unsigned card. The student dashboard became the counts and cards in Figure 3. The teacher dashboard became the workload home and the class tabs. Create assignment became the teacher form. Assignment detail became the student card and the assignments page, with priority, status, countdown, and estimate. Reminders became Figure 5. Reports became Figure 6. The built screens are in colour and use a shared sidebar, which the pencil wireframes did not, but a reader of the specification can still point at each wireframe and then at a figure in this chapter.")

    # ===================== 6 =====================
    h1("6. Conclusion")
    p("This chapter closes the account of the project. It summarises what was delivered, names the contributions, states what was left for later, and records the constraint that shaped the design.")
    h2("6.1 Summary")
    p("The Assignment Reminder System, Assignify, is a class web application for the University of Southern Punjab final-year project. It came from a specification that compared Moodle, Canvas, and Google Classroom and then asked for a smaller system centred on priority, severity, and a time estimate. The built system provides that centre, plus the class tools needed to demonstrate a real enrolment: join codes, PDF submission, quizzes, a weighted gradebook, materials, announcements, a forum, and an administrator for departments and subjects.")
    p("Students and teachers sign in with a hashed password and a token. Five failures lock the account. Each enrolled student has a personal assignment row. Reminders are red, yellow, or green according to the hours remaining and the priority, and they are not duplicated. Late PDF uploads are rejected. Reports chart the week or the month and download as a PDF. The database for the submitted copy is a SQLite file.")

    h2("6.2 Contributions")
    bullet("A reminder severity rule defined on the clock and the priority, with a duplicate guard, implemented and tested.")
    bullet("An hour estimate defined on the description, the attachments, and the days remaining, with a teacher override and a student adjustment.")
    bullet("A portable class workspace that keeps the Classroom join code and drops the vendor cloud, so the database can move on a USB drive.")
    bullet("A traceable narrowing of the specification: in-app reminders instead of SMS and push, teacher-owned priority, SQLite instead of MySQL, and an administrator role the specification had not drawn.")

    h2("6.3 Future work")
    p("A later version could schedule reminder generation without Docker, by registering the existing command with the operating system's scheduler. It could send the same notification through SMTP when a password is configured, which the mail backend already allows for other messages. It could add SMS or browser push if a deployment has a gateway and a reason to maintain it. It should not add those channels by weakening the rule: the severity should remain the one in Chapter 4.")
    p("A learned estimate would need consented historical data this project does not have. Until that data exists, the formula should stay. A connector to Moodle or Classroom would help a campus that already has courses, and it would make the USB demonstration harder, so it belongs after the viva rather than inside it. A signed acceptance test with a real section would strengthen the usability claim that this report supports only with the interface and the automated suite.")

    h2("6.4 Reflection")
    p("The useful constraint was the decision to keep the estimate and the severity recomputable. Every time a library offered a richer notification product, the question was whether the examiner could still do the arithmetic. That question removed Firebase from the build and kept the Reminders screen plain. The same constraint removed a trained model. The specification had already asked for a suggested time. A formula answered that request without inventing accuracy the data could not support.")
    p("The awkward constraint was the difference between a two-role specification and a three-role university class. Departments and subjects do not belong to a single teacher, and a public registration form should not be able to create an administrator. Adding the role, the separate sign-in, and the guard on the last administrator made the system fit the department more closely than the original wireframes did. Recording that addition here is part of finishing the project honestly.")

    # ===================== 7 =====================
    h1("References")
    p("The references below are the documents and frameworks the project relied on. Web addresses are given so an examiner can open the same page. They were current at the time of writing.")
    bullet("Moodle. Assignment activity. https://docs.moodle.org/en/Assignment_activity")
    bullet("Instructure. Canvas LMS instructor documentation. https://community.instructure.com/")
    bullet("Google. About Google Classroom. https://support.google.com/edu/classroom/")
    bullet("Fielding, R. T. Architectural Styles and the Design of Network-based Software Architectures. Doctoral dissertation, University of California, Irvine, 2000.")
    bullet("Django Software Foundation. Django documentation, version 5.2. https://docs.djangoproject.com/")
    bullet("Encode. Django REST framework. https://www.django-rest-framework.org/")
    bullet("Jones, M., Bradley, J., and Sakimura, N. JSON Web Token (JWT), RFC 7519. IETF, 2015.")
    bullet("Meta Open Source. React documentation. https://react.dev/")
    bullet("Bootstrap team. Bootstrap 5 documentation. https://getbootstrap.com/docs/5.3/")
    bullet("Chart.js. Chart.js documentation. https://www.chartjs.org/docs/")
    bullet("SQLite Consortium. SQLite documentation. https://www.sqlite.org/docs.html")
    bullet("PostgreSQL Global Development Group. PostgreSQL 16 documentation. https://www.postgresql.org/docs/16/")

    from assignify_report_appendices import add_lettered_appendices
    add_lettered_appendices(h1, h2, p, bullet, table)
    return b


def add_traceability(h2, p, bullet, table):
    h2("Traceability, accounts, and worked numbers")
    p("The appendices hold the material a reader needs beside the chapters: the trace from each requirement to a test, the demonstration accounts, the files to copy, the API routes, and worked numbers for severity and the hour estimate.")
    h2("8.1 Requirement traceability")
    p("Table 4 in Chapter 4 is the short map from FR-01 to FR-12. This appendix adds the module and the test, so a reader can move from a sentence in the specification to a place in the software.")
    table(
        "Traceability from SRS functions to modules and tests",
        ["SRS function", "Module", "Evidence"],
        [
            ["FR-01 Registration and login", "Authentication", "Register, login, and lockout tests"],
            ["FR-02 Role dashboards", "Access control", "Role refusal and admin-list tests"],
            ["FR-03 Create assignment", "Assignments", "Fan-out test"],
            ["FR-04 Edit and delete", "Assignments", "Change log on update and delete"],
            ["FR-05 Student view", "Dashboards", "Figure 3 and Figure 4"],
            ["FR-06 Priority", "Priority", "Teacher-ownership test; dashboard sort"],
            ["FR-07 Progress status", "Assignments", "Overdue test; submitted status"],
            ["FR-08 Reminder generation", "Reminders", "Severity and de-duplication tests"],
            ["FR-09 Overdue detection", "Reminders", "Overdue marking test"],
            ["FR-10 Notification delivery", "Reminders", "Figure 5; SMTP optional"],
            ["FR-11 Dashboards", "Dashboards", "Figures 3 to 7"],
            ["FR-12 Filter and sort", "Dashboards", "Priority, status, subject, and deadline filters"],
        ],
    )

    h2("8.2 Demonstration accounts")
    p("The seed command sets the three accounts below. They are for the laboratory demonstration, not for a production campus. A database copied from the development machine may also contain accounts created during the project. Those accounts keep the passwords their owners set, unless the seed command is run again, in which case only the three seeded passwords are reset.")
    table(
        "Seeded demonstration accounts",
        ["Role", "Email", "Password", "Page"],
        [
            ["Administrator", "admin@ars.edu", "Admin123!", "/admin-login"],
            ["Teacher", "teacher@ars.edu", "Teacher123!", "/login"],
            ["Student", "student@ars.edu", "Student123!", "/login"],
        ],
    )

    h2("8.3 What to copy")
    p("The submitted folder should contain this report, the Software Requirements Specification, the source, and the database file backend/db.sqlite3. The media folder should be copied if the demonstration includes a material or a submission file, because those bytes are not inside the database. The virtual environment and the Node modules should be created again on the examination machine. Chapter 10 gives the commands.")

    h2("8.4 API routes")
    p("All routes below are under the API prefix except the Django admin site. Protected routes expect Authorization: Bearer and the access token. The list is the surface an examiner can try with the browser or with an API client. It is not a second product.")
    table(
        "Selected API routes",
        ["Area", "Route", "Purpose"],
        [
            ["Auth", "/api/auth/register/", "Create an account from the official sheet"],
            ["Auth", "/api/auth/login/", "Return access and refresh tokens"],
            ["Auth", "/api/auth/me/", "Return the signed-in user"],
            ["Classes", "/api/classes/", "List and create classes"],
            ["Classes", "/api/classes/join/", "Enrol with a join code"],
            ["Assignments", "/api/assignments/teacher/", "Teacher create and list"],
            ["Assignments", "/api/assignments/student/", "Student list"],
            ["Assignments", "/api/assignments/student/<id>/submit/", "PDF submission"],
            ["Reminders", "/api/notifications/", "List reminders"],
            ["Reminders", "/api/notifications/run/", "Generate reminders"],
            ["Analytics", "/api/analytics/", "Weekly or monthly counts"],
            ["Analytics", "/api/analytics/pdf/", "Download the report PDF"],
            ["Quizzes", "/api/quizzes/", "List and create quizzes"],
            ["Content", "/api/content/", "Class materials"],
            ["Gradebook", "/api/gradebook/", "Weighted results"],
        ],
    )

    h2("8.5 Worked severity cases")
    p("The cases below use the rule in Section 4.3. They can be recomputed in the viva without opening the source. Priority medium leaves the base severity unchanged. Priority high lifts the base severity by one step, and it does not lift high any further. Priority low does not lower a severity.")
    table(
        "Worked severity cases",
        ["Hours left", "Priority", "Base", "Stored", "Colour"],
        [
            ["10", "Medium", "High", "High", "Red"],
            ["10", "High", "High", "High", "Red"],
            ["50", "Medium", "Medium", "Medium", "Yellow"],
            ["50", "High", "Medium", "High", "Red"],
            ["100", "Low", "Low", "Low", "Green"],
            ["100", "High", "Low", "Medium", "Yellow"],
            ["200", "High", "None", "None", "No card"],
            ["Negative", "High", "None", "Overdue", "No new card"],
        ],
    )
    p("The negative case is overdue marking rather than a reminder. If the row is already submitted or completed, the status is left alone. If a high card for the 10-hour case already exists, a second run does not insert another high card. Changing the priority later can justify a new severity, because the log key includes the severity. The implementation therefore treats a lifted severity as a different reminder, which is what the student should see if the teacher raises the priority.")

    h2("8.6 Worked estimate cases")
    table(
        "Worked hour-estimate cases",
        ["Input", "Calculation", "Hours"],
        [
            ["300 words, 2 files, 4 days", "2 + 1 + 2", "5.0"],
            ["Teacher types 6", "Override", "6.0"],
            ["Student then types 3.5", "Adjustment wins", "3.5"],
            ["Empty description, 0 files, 1 day", "0 + 0 + 0.5, floor 1", "1.0"],
            ["Short prompt, deadline in 10 days", "Day term capped at 7", "Uses 7 days"],
        ],
    )
    p("The empty-description case shows the floor. A tiny prompt still estimates at least one hour, which prevents the dashboard from telling a student that the work will take no time. The ten-day case shows the cap. Distant work does not accumulate half an hour a day without limit. The teacher override is the escape when the cap or the floor is wrong for a particular task. The student adjustment is the escape when the student already knows the task will take longer or shorter than the rule says. Neither escape is silent: the stored numbers are the ones the card prints.")

def add_glossary(h2, p, bullet, table):
    h2("Glossary")
    p("The terms below are the ones an examiner is most likely to meet on the screens and in the earlier chapters. Each entry is the meaning used in this report.")
    p("Assignify. The name shown in the application sidebar. It is the Assignment Reminder System.")
    p("Assignment row. The personal record that joins one assignment to one student. Priority, status, and hours live on the row, not on the assignment alone, so two students can carry different priorities for the same published task.")
    p("Effective hours. The student's adjusted hours when they exist, otherwise the estimated hours.")
    p("Join code. The six-character code generated for a class. A student enrols by typing it once.")
    p("Severity. The reminder level high, medium, or low, computed from hours remaining and then lifted by one step when the priority is high.")
    p("Overdue. The status of a student row whose deadline has passed and which is neither submitted nor completed.")
    p("Seed. The command that inserts the demonstration administrator, teacher, student, class, and sample coursework, and that resets the three demonstration passwords.")

def add_deployment(h2, p, bullet, table):
    h2("Implementation and deployment plan")
    p("This chapter records how the system was built and how an examiner starts it on another computer. The laboratory path uses a SQLite file. Docker is the alternative when PostgreSQL is wanted.")
    h2("10.1 Implementation record")
    p("The build followed the order in Section 3.4. Accounts and the registration sheet came first. Departments, subjects, and classes came next. Assignments, estimates, submissions, and reminders formed the middle of the project. Quizzes, the gradebook, materials, announcements, and the forum completed the class. The administrator screens and the separate administrator login were added when catalogue management no longer fitted the teacher role. Tests were extended each time a rule was added, which is why the suite reads as a list of rules rather than as a single end-of-project script.")
    p("The interface was built against the API rather than against invented sample arrays. When a card shows an estimate, the number came from the estimate function. When a badge shows an unread count, the number came from notifications that have no read time. That coupling is why a screenshot in Chapter 5 is evidence about the system and not only about the stylesheet.")

    h2("10.2 Deployment on a laboratory PC")
    p("The examination machine needs Windows 10 or 11, or Linux or macOS; Python 3.12, or 3.11 or newer; Node.js with npm; about a gigabyte of free disk after the packages install; and a current Chrome, Edge, or Firefox. Docker is optional. Git is optional if the folder is copied rather than cloned. Redis is not required.")
    p("Copy the project folder. Copy backend/.env.example to backend/.env and leave the database URL as sqlite:///db.sqlite3. If a demonstration database was brought on a USB drive, place that file at backend/db.sqlite3 before starting, and place backend/media beside it if files were uploaded. Create a virtual environment in the project folder, install the Python requirements from backend/requirements.txt, and install the Node packages from the frontend folder. If the database file is absent, run migrations and the seed command from the backend folder. If the file is present and was produced by this version of the source, migrations are harmless and the seed command is optional. Skip the seed command when the copied file should keep its existing demonstration passwords.")
    p("Start the API from the backend folder with the development server. Start the client from the frontend folder with the development script. Open the client at http://localhost:5173. Sign in with a seeded account from Appendix 8.2 or with an account that was already in the copied database. Generate reminders from the backend folder with the reminder command when the viva should show a fresh card. Stop both processes when the demonstration ends. The database file can be copied back to the USB drive after the server has stopped, so the file is not copied mid-write.")
    p("The Docker path is the alternative, not the one required for the USB copy. Docker Compose starts PostgreSQL, Redis, the API, a worker, a scheduler, and the client. Migrations and the seed command then run inside the API container. The page is still http://localhost:5173. Data in that mode lives in a Docker volume, not in the SQLite file, so a USB demonstration should use the file path above.")

    h2("10.3 Moving the database")
    p("SQLite is the reason the move is a copy rather than an import. The file is backend/db.sqlite3. On the other PC the environment file must still point at sqlite:///db.sqlite3, which is the default in the example file. There is no dump to restore and no MySQL server to create. If the source on the other PC is the same version, the file opens. If a later migration exists, the migrate command updates the file. The seed command should be used only when a fresh demonstration catalogue is wanted, because it resets the three seeded passwords.")
    p("Uploaded bytes are the part that surprises people. An avatar, a material, an assignment attachment, and a submitted PDF are files under backend/media. The database stores their relative paths. Copy the media folder with the database or those downloads will be missing even though the rows are present. Stop the server before copying so SQLite has folded any temporary write-ahead data into the main file.")

    h2("10.4 Troubleshooting")
    p("If the interface cannot reach the API, confirm that Django is on port 8000 and Vite is on port 5173, and that the client is opened at localhost rather than as a file. If registration says the number was not found, the official sheet was not read or the number is absent; an administrator can still create the account. If a password-reset message does not arrive, the SMTP password is empty. Login and reminders still work. If a second reminder run appears to do nothing, that is the duplicate rule. If a file is rejected, it is either not a PDF or the deadline has passed. If a student sets a priority and the value does not change, that is the teacher-ownership rule, not a failed save.")

def add_user_guide(h2, p, bullet, table):
    h2("User guide")
    p("This chapter is the operating guide for the student, the teacher, and the administrator. It assumes the two processes in Chapter 10 are already running and that a browser is open at the client address.")
    h2("11.1 Who this guide is for")
    p("This guide is for the student, the teacher, and the administrator who will click the demonstration, and for the examiner who wants the same steps without reading the source. It assumes Chapter 10 has already started the two processes and that a browser is open at the client address.")

    h2("11.2 System requirements")
    p("Use a current Chrome, Edge, or Firefox on a machine that can reach localhost. A narrow window is supported: the sidebar moves under the header. A phone can open the same pages. The guide was written against the desktop layout shown in Chapter 5. No plugin is required. JavaScript must be enabled, because the client is a React application.")

    h2("11.3 Student operating instructions")
    p("Open the sign-in page. Enter the student email and password. The home page is the dashboard. Read the four counts before the list. Use the priority filter to see only high, medium, or low work, the status filter to see assigned, in progress, completed, or overdue work, and the subject box to narrow by subject name. Open a card to see the assignment. If the estimate looks wrong for the way you work, set an adjusted number of hours. Do not expect the priority badge to change when you edit it; the teacher owns that field.")
    p("Submit from the assignment before the deadline. The file must be a PDF. After the deadline the same action is refused and nothing is stored. Join a further class from My classes by typing the code the teacher reads out. Open a class to read materials, take a quiz while it is open, read announcements, and use the forum. Open Reminders to read colour-coded cards and mark them read. Open Reports to switch between weekly and monthly and to download the PDF. Open Profile to change the name, the password, or the mail preference.")

    h2("11.4 Teacher operating instructions")
    p("Sign in on the same page as the student, with the teacher account. The home page is the workload view. Open a class or create one. Copy the join code for the students. Create an assignment with a title, a description, a deadline, and, when you know the effort, a suggested number of hours. Attach reference files if the work needs them, up to five. After students have rows, set the priority and the status that the class should see. High priority will lift reminder severity. Grade a submission after the PDF is in, and leave feedback. Build a quiz with questions and open it for the attempt window. Post a material and an announcement when the class needs them. Open the gradebook to see the weighted result. The default split is 60 percent assignments and 40 percent quizzes, and it can be changed on the class.")

    h2("11.5 Administrator operating instructions")
    p("Open the administrator sign-in page rather than the student page. Sign in with the administrator account. Create a department, then a subject inside it, before teachers need that subject on a class. Create a user when the official sheet does not contain the person. Do not remove the last administrator. Student and teacher passwords that were forgotten can be replaced here when mail is not configured.")

    h2("11.6 Interface overview")
    p("Unsigned pages are the split card. Signed-in pages are the sidebar and a main column. Blue text is a link or a quiet action. Filled buttons are the primary action, such as sign in, join, or download. Red text is a destructive or warning action, such as leave class, or an overdue count. Badges carry the priority and the status so the card can be read without opening it. The reminder badge on the sidebar is the unread count, not the total number of tasks.")

    h2("11.7 Maintenance")
    p("Keep the environment file out of any public copy if it later contains an SMTP password. The example file ships with that password empty. Take a copy of the database file before a demonstration that might change rows, using the backup command or an ordinary file copy while the server is stopped. Update Python and Node packages only when a developer is present; the examination copy should stay on the versions named in the requirements files. Adding a feature should keep the reminder rule in one function so the worked cases in Appendix 8.5 remain true.")

    h2("11.8 Glossary of screen terms")
    p("Due in 24h means the deadline is inside one day, which is the high window before priority is considered. Due this week on the assignments page is the seven-day window. Est. is the effective hours. High, medium, and low badges are priority, not severity. The coloured edge on a reminder is severity. Submitted means a PDF is stored. Completed means the work is finished in the teacher's record. Overdue means the deadline passed without either of those. The join code is not a password and does not sign a student in.")
