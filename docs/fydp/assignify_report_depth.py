"""Additional chapters that expand the FYDP-II report from the SRS and the source."""


def add_module_design(h2, p, bullet, table):
    h2("Detailed design of the specified modules")
    p("Chapter 3 named the ten modules. This chapter specifies each one the way a design chapter should: who acts, what is stored, what is refused, and which sentence of the Software Requirements Specification the behaviour answers. The aim is that a reader who has only the FYDP-I handbook can still find every promised behaviour, and can also see the behaviour the handbook did not yet name.")

    h2("12.1 Authentication in detail")
    p("Registration begins with a registration number rather than with a role dropdown. The lookup reads the official sheet and returns the name and whether the person is a student or a teacher. An unknown number stops the flow before a password is accepted. A number that already has an account is refused, so one person cannot hold two logins for the same registration. The visitor then chooses a password. The server hashes it and stores the hash, the email, the name, and the role from the sheet. The response is a pair of tokens, so the new user is signed in without a second form.")
    p("Login is email and password. The server finds the user, refuses the attempt when the lock time is still in the future, and checks the password against the hash. A mismatch increments the failure count. At five failures the lock time is set fifteen minutes ahead and the count can be cleared on the next legal success after the lock expires. A match clears the failure count, clears the lock, and returns an access token and a refresh token. The access token expires after twenty-four hours. The client may exchange the refresh token for a new access token without asking for the password again, until the refresh token itself expires.")
    p("The forgotten-password path accepts an email and, when SMTP is configured, sends a link that carries a user identifier and a token. The reset page posts that pair with a new password. The new password is hashed. The lock is cleared. When SMTP is not configured the API still accepts the request shape, and the mail is skipped, which is why an examiner who has not set a mail password should reset a forgotten demonstration password through the administrator rather than through the inbox.")
    p("Change password, from the profile, asks for the current password and the new one. The current password is checked against the hash before the new hash replaces it. A student who is merely signed in cannot skip that check by calling the endpoint with only a new password. Profile also updates the display name and the preference for mail. The avatar, when set, is an image file stored under the media directory.")

    h2("12.2 Access control in detail")
    p("Every protected view starts from the token. A missing token, a damaged token, or an expired token is an authentication failure, and the client drops the stored tokens and returns to sign-in. A valid token identifies the user. The view then asks what the role is allowed to do. Student-only actions include submitting a PDF and adjusting hours. Teacher-only actions include creating an assignment, grading, and setting priority. Administrator-only actions include listing users and editing departments. A check that lives only in the React route is not treated as sufficient, because a request can be made without the route.")
    p("The public registration path cannot create an administrator. The test that tries to do so is part of the suite, so a later change that adds a role field to the public form will fail until someone deliberately redesigns that rule. The administrator list is hidden from students. A teacher who is not staff cannot grant rights. The last active administrator cannot be demoted or deactivated, which keeps a recovery path inside the system.")

    h2("12.3 Classes, departments, and subjects")
    p("A department has a name, a short code, and a description. A subject belongs to one department and has its own name and code. A class belongs to one subject, and saving the class copies the subject's department onto the class so a class cannot point at a subject in one department and a department field that disagrees. The teacher who creates the class is stored on it. The join code is generated if the client did not supply one, from an alphabet that avoids ambiguous characters, and it is unique. Start and end dates are optional. The assignment weight and the quiz weight default to 60 and 40. An archived class is hidden from the join lookup so an old code cannot enrol a new student.")
    p("Joining is a single code. The code is stripped and compared without case sensitivity. An unknown code is an error. A code for an archived class is an error. A student who is already enrolled is not enrolled again; the unique pair of class and student is the guarantee, and the view also checks before it writes. Leaving removes that enrolment. It does not delete the class, and it does not delete assignments other students still have. A teacher can also enrol a student directly when the code is inconvenient, which is the same enrolment row.")
    p("Sections are the weekly structure on the class overview. A section has a title and a week label. The seeded class shows a requirements week so the overview is not an empty list during the demonstration. Sections do not themselves hold the assignment deadline. They describe the teaching sequence. The assignment remains the object with the clock.")

    h2("12.4 Assignments and submissions")
    p("Creating an assignment requires a class the teacher owns, a title, a description, and a deadline. The suggested hours are optional. The maximum score defaults to 100. Attachments are optional and stop at five. On create, the server writes the assignment, writes one student row for each current enrolment, and sets the estimated hours from the rule. A student who joins later receives a row for existing assignments through the enrolment path, so a late joiner is not invisible to work already published.")
    p("Editing an assignment updates the fields and writes a change log. Estimated hours are refreshed on rows whose student has not stored an adjustment, so a teacher who lengthens the description does not silently discard a student's own plan. Deleting writes the log first, including the title as plain text, and then deletes the assignment. Student rows disappear with it because they are tied to the assignment. The log remains understandable because the title was copied.")
    p("Submission accepts one or more files and only from the student who owns the row. Each file must be a PDF, judged by the name or the content type. An empty upload is refused. A clock that is past the deadline is refused, and the refusal writes nothing, so a rejected attempt cannot later be graded as if it had arrived. A successful submission creates the submission, stores each file, and sets the student row's status to submitted. Grading is a later teacher action. The grade is a number inside the maximum score. Feedback is text. The grader and the time are stored.")
    p("The status values an examiner will see are assigned, in progress, submitted, completed, and overdue. Assigned is the initial value. In progress and completed are teacher-set. Submitted is set by a successful upload. Overdue is set by the clock when the deadline has passed and the status is neither submitted nor completed. The filters on the student pages expose these values, with the assignments page also offering the deadline windows overdue, 24 hours, three days, and seven days.")

    h2("12.5 Quizzes, communication, and materials")
    p("A quiz belongs to a class and has a title, an open time, a close time, and a duration. Questions belong to the quiz. Choices belong to the question. A student starts an attempt while the quiz is open and submits answers before the duration or the close time ends. Multiple-choice questions are scored by comparing the selected choice with the choice marked correct. The attempt stores the score. A teacher can review attempts. The quizzes-taken count on the reports page is the number of attempts, which is why a class with no quiz shows zero without affecting the assignment completion rate.")
    p("Announcements belong to a class. Creating one can notify enrolled students, which is a notification row rather than a reminder severity. The forum has topics and posts under a class. Direct messages are stored by the API between users. The student sidebar does not add a separate messages item; the demonstration path for communication is the announcement and the forum on the class page, which matches the decision recorded in the scope.")
    p("A material belongs to a class, has a title, and may have a file. Downloading the file increments a counter, so the teacher can see that the file was fetched. Deleting a material removes the row. The file on disk is the same media path pattern used by avatars and submissions. Copying the project without the media folder leaves the row and loses the bytes.")

    h2("12.6 Gradebook")
    p("The gradebook reads the class weights and the scores that exist. Assignment scores come from graded submissions. Quiz scores come from attempts. Each side is averaged for the student, then combined by weight. With the default 60 and 40, a student whose assignment average is 80 and whose quiz average is 50 receives 0.6 times 80 plus 0.4 times 50, which is 68. If the class has assignments and no quiz scores yet, the quiz term is not forced in as zero; the assignment average stands for the work that exists. The class page states the weights so the number is not a surprise. Comments on a grade can be stored against the result when a teacher needs a sentence as well as a figure.")

def add_security(h2, p, bullet, table):
    h2("Security and integrity")
    p("This chapter states what the running system protects and what it does not claim to protect. The controls are the ones an examiner can see in the source: hashed passwords, a signed token, role checks, and rules that refuse a write.")
    h2("13.1 What is protected")
    p("The password is the main secret. It is hashed with PBKDF2, salted by Django's hasher, and never returned by the profile or the user list. A database file copied onto a USB drive therefore contains hashes, not passwords. That is why this report can describe the demonstration passwords in an appendix and still tell a reader not to expect the hash to open. The demonstration passwords are known because the seed command sets them, not because the file was decrypted.")
    p("The access token is a signed JWT. It is not the password, and it is not stored as a server session. Changing the server secret invalidates tokens already issued, which only forces a new login. Role checks sit on the views. Unique constraints sit on enrolment and on the student-assignment pair. File type checks sit on the submission view. The lockout sits on the login view. Each control is local and testable, which is the security posture a final-year system can honestly claim. It is not a claim of a security audit.")

    h2("13.2 What is intentionally local")
    p("The laboratory copy uses HTTP because both processes are on the same machine. The specification asked for HTTPS so that a password crossing a network cannot be read. When the system is placed on a host, TLS belongs at the reverse proxy. The application already sends the token in a header and does not put the password in a URL. CORS is limited to the client origins in the environment file, which by default are localhost on port 5173. A browser on another origin cannot silently call the API.")
    p("The environment file holds the Django secret and, when mail is used, the SMTP password. The example file ships with the mail password empty and with a placeholder secret. A public copy of the project should keep that password empty. The report does not print a live mail secret. Reminder generation does not need one.")

    h2("13.3 Integrity rules")
    p("A student row cannot be duplicated for the same assignment. An enrolment cannot be duplicated for the same class. A join code cannot be duplicated across classes. A department code is a short identifier rather than a free paragraph. Deleting an assignment does not leave a student row pointing at nothing, because the row depends on the assignment. The change log keeps the title so the history does not depend on a row that has gone. Overdue marking will not overwrite submitted or completed, so a successful upload cannot be reclassified as missed by a later reminder run. Estimate refresh will not overwrite a student adjustment. These rules are the practical meaning of the specification's data-integrity requirement.")

def add_data_dictionary(h2, p, bullet, table):
    h2("Data dictionary")
    p("The dictionary lists the fields an examiner is most likely to be asked about. Types are the Django fields. Optional means the column may be null or blank. The full schema is created by migrations and can be inspected in the SQLite file after migrate.")

    h2("14.1 People and catalogue")
    table(
        "User, department, and subject fields",
        ["Record", "Field", "Notes"],
        [
            ["User", "email", "Login name, unique"],
            ["User", "name", "Display name"],
            ["User", "role", "Student, teacher, or administrator"],
            ["User", "registration_number", "From the official sheet"],
            ["User", "password", "PBKDF2 hash, not the password"],
            ["User", "failed_login_count", "Reset after success or lock expiry"],
            ["User", "locked_until", "Empty when the account is not locked"],
            ["User", "avatar", "Optional image path"],
            ["Department", "name, code, description", "Catalogue owned by the administrator"],
            ["Subject", "name, code, department", "A class points at one subject"],
        ],
    )

    h2("14.2 Class and enrolment")
    table(
        "Class, section, and enrolment fields",
        ["Record", "Field", "Notes"],
        [
            ["Class", "name", "Shown on the class card"],
            ["Class", "subject, department", "Department follows the subject"],
            ["Class", "join_code", "Six characters, unique"],
            ["Class", "teacher", "Owner of the class"],
            ["Class", "assignment_weight, quiz_weight", "Default 60 and 40"],
            ["Class", "is_archived", "Blocks new joins"],
            ["Section", "title, week", "Overview list only"],
            ["Enrolment", "class, student", "Unique together"],
        ],
    )

    h2("14.3 Assignment and reminder")
    table(
        "Assignment, student row, and notification fields",
        ["Record", "Field", "Notes"],
        [
            ["Assignment", "title, description, deadline", "Published once to the class"],
            ["Assignment", "teacher_suggested_hours", "Overrides the formula when set"],
            ["Assignment", "max_score", "Default 100"],
            ["Attachment", "file, original_name, size", "At most five"],
            ["Change log", "change_type, details, title", "Created, updated, or deleted"],
            ["Student row", "priority", "High, medium, or low; teacher-set"],
            ["Student row", "status", "Assigned through overdue"],
            ["Student row", "estimated_hours", "From the rule or the teacher"],
            ["Student row", "student_adjusted_hours", "Student-set; wins when present"],
            ["Notification", "severity, title, body, read_at", "The reminder card"],
            ["Reminder log", "student row, severity", "Stops a duplicate"],
        ],
    )

def add_test_catalogue(h2, p, bullet, table):
    h2("Test catalogue")
    p("Each entry states the condition, the action, and the result the suite expects. The entries match the behaviours in Table 6. They are written so a reader can repeat the idea by hand if the automated run is not convenient.")

    h2("15.1 Accounts")
    p("The sheet parser is given a table with a student header and a teacher header. It returns the two kinds of row rather than a single undifferentiated list. Registration then uses a known student number, sets a password, and receives tokens. The same flow with a teacher number stores the teacher role. An unknown number produces an error and no user. A second registration with a number that already succeeded produces an error. A visitor who posts the administrator role on the public form does not become an administrator.")
    p("Lockout uses one account and five wrong passwords. After the fifth, a correct password is still refused while the lock time is in the future. The failure count and the lock time are the columns that prove the rule, not a message alone. A student token that requests the user list is refused. An administrator token that requests the user list is accepted, and the administrator can grant rights. A request that would remove the last administrator is refused.")

    h2("15.2 Classes and assignments")
    p("A student token and a valid join code create one enrolment. Repeating the call does not create a second enrolment. A teacher creates an assignment on a class that already has a student. The student gains one row, and the estimated hours are at least the floor of the rule. When the assignment is created with a teacher-suggested time of six hours, the row stores six, which shows the override beating the formula. A student token that posts a new assignment is refused before any row exists.")
    p("A row whose deadline is an hour in the past, and whose status is still assigned, becomes overdue when overdue marking runs. A row that is already submitted is not rewritten as overdue. Severity is checked at ten hours, at a point inside three days, and at a point inside seven days, against high, medium, and low. Reminder generation on a row inside the window inserts one notification. A second generation inserts no further notification for that severity.")
    p("A student submission with a PDF before the deadline stores the file and sets submitted. The same call after the deadline returns a bad request and leaves the file count unchanged. A student patch that tries to set priority to high is rejected. A student call to the teacher manage route is forbidden. A teacher patch on that route sets priority and status. A student patch that sets adjusted hours to 3.5 is stored, and the effective hours become 3.5.")

    h2("15.3 Quizzes, grades, and materials")
    p("A quiz with a correct choice is started and submitted by the student. The attempt score matches the automatic mark. An announcement created for the class produces a notification for the enrolled student. The gradebook, given assignment and quiz scores and the default weights, returns the weighted combination rather than a plain average of every raw mark. Downloading a material increases its download count by one. Together these tests show that the class tools around the reminder rule are wired to the database, not only drawn in the client.")

    from assignify_report_figures import add_test_cases
    add_test_cases(h2, p, table)

def add_walkthrough(h2, p, bullet, table):
    h2("A demonstration walkthrough")
    p("The walkthrough is the viva script written as prose. It takes the seeded data and the rules already stated, and it says what the examiner should see. It assumes the two processes are running and reminder generation has been executed once on the day of the demonstration so the reminder sentence matches the clock as closely as the stored text allows.")

    h2("16.1 Administrator")
    p("Open the administrator sign-in page shown in Chapter 5. Sign in with the seeded administrator. Open users and confirm that the seeded teacher and student exist and that their roles are teacher and student. Open departments and confirm that a department such as Computer Science is present, then open subjects and confirm that Software Engineering sits under it. Do not delete the administrator. Sign out. This minute shows that the catalogue is data, not a heading typed into the class form only.")

    h2("16.2 Teacher")
    p("Sign in as the teacher. Open the workload home. Open BSCS Final Year. Read the join code and the weights. Open assignments and show the seeded assignment, including the deadline and the suggested hours if they were set. Open a student row and show that priority and status are editable here. Open materials, the quiz, the announcement, and the forum far enough to show that each tab has content or an empty state that invites the teacher to add some. Open the gradebook and show the weight split. Sign out.")

    h2("16.3 Student")
    p("Sign in as the student. Stop on the dashboard. Read the four counts aloud and compare them with the card. Point at the hours left, the estimate, the priority badge, and the status. Change the priority filter and show that the list follows it. Open assignments and show the calendar and the deadline windows. Open reminders and read the colour line and the card. Open reports, switch the window, and download the PDF if a file save is appropriate. Open the class, show the enrolment list and the tabs, and do not submit a late file if the deadline has passed. If the deadline has not passed, submit a small PDF and return to the dashboard to show the status change to submitted.")

    h2("16.4 The arithmetic, spoken")
    p("With the dashboard still visible, compute one severity and one estimate in front of the examiner. Take the hours left printed on the card. Place it in the 24-hour, 3-day, or 7-day window. Apply the priority lift if the badge says high. Name the colour. Then, if the card's estimate is a teacher number, say that the formula was not used. If it is not, sketch the word, file, and day terms. This spoken minute is the result of the project. The rest of the walkthrough shows that the class around that minute is real.")

def add_error_catalogue(h2, p, bullet, table):
    h2("Error catalogue")
    p("The messages below are the ones a careful demonstration can provoke. They are evidence that the server, not the stylesheet, decides. Wording in the client may shorten the sentence; the status and the decision stay.")
    table(
        "Decisions the API refuses",
        ["Situation", "Decision"],
        [
            ["Unknown registration number", "No account is created"],
            ["Duplicate registration number", "No second account"],
            ["Five bad passwords", "Locked for fifteen minutes"],
            ["Student creates an assignment", "Forbidden"],
            ["Student lists all users", "Forbidden"],
            ["Student sets priority", "Rejected; teacher owns the field"],
            ["Public form asks to be administrator", "Rejected"],
            ["Join code unknown or archived", "No enrolment"],
            ["Second join of the same class", "No duplicate enrolment"],
            ["More than five attachments", "Assignment files refused"],
            ["Submission with no file", "Refused"],
            ["Submission that is not a PDF", "Refused"],
            ["Submission after the deadline", "Refused and nothing stored"],
            ["Grade before any submission", "Refused"],
            ["Grade that is not a number", "Refused"],
            ["Remove the last administrator", "Refused"],
        ],
    )
    p("A refusal that writes nothing is the important kind. The late submission is the example used in the objectives: the deadline is a rule, not a warning the client may ignore. The duplicate enrolment and the duplicate reminder are the same kind of rule applied to identity rather than to time. The lockout is the same kind of rule applied to guessing.")

def add_srs_relation(h2, p, bullet, table):
    h2("Relation of the report to the SRS handbook")
    p("The handbook is a 66-page Software Requirements Specification titled Assignment Reminder System. Its first movement introduces the project and then spends the body of Chapter 1 on Moodle, Canvas, and Google Classroom, including modules, functional requirements, non-functional requirements, and UML diagrams for each. Chapter 2 of the handbook is the comparison table. Chapter 3 is the proposed system: scope, ten modules, twelve functional requirements, twelve non-functional requirements, UML diagrams, and eight wireframes. Chapter 4 is the tools and techniques table. This report does not reprint the handbook's prose. The drawings from page 13 of the handbook onward are placed in Chapters 2 and 4, beside the difference between the drawing and the system that runs.")
    p("Names follow the handbook's cover except where this report must not repeat a name that is no longer part of the submitting group. The authors of this FYDP-II report are Aqsa Malik, registration number BSCS-023R22P-32, and Rida Zahra, registration number BSCS-023A22-2. The supervisor is Sir Qasim Niaz. The institute is the University of Southern Punjab, Department of Computer Science and IT, Multan. The year is 2026. The product subtitle in the handbook, a smart web application for managing assignments and sending automated deadline reminders, is the subtitle on the cover of this report.")
    p("The handbook's proposed name, Assignment Management and Reminder System, and the title Assignment Reminder System, are the same project. The interface name Assignify was chosen so the sidebar could stay short. The report uses both, and it uses them consistently: Assignify for the screens, Assignment Reminder System for the project. An examiner moving from the handbook's wireframe WF-02 to Figure 3 of this report, or from WF-06 to the reminders figure, or from WF-07 to the reports figure, is looking at the specified screen after it was built.")
    p("Where a handbook sentence could not be implemented without changing the product into Moodle, the report says so in the gap analysis and again in the conclusion. The handbook itself had already limited the scope to academic assignment management and had allowed later integration rather than requiring it on day one. FYDP-II used that permission. The centre the handbook marked with a double tick, priority, urgency, severity, countdown, and time estimation, is the centre that the tests and the screenshots defend.")

def add_operational_limits(h2, p, bullet, table):
    h2("Operational limits")
    p("The local demonstration is one machine and a small number of users. SQLite is the right database for that shape and the wrong database for a crowded public server with many writers. Moving to PostgreSQL is the documented next hosting step, and it does not require a new model layer. The development servers are the right servers for a viva and the wrong servers for a public launch. Gunicorn and nginx in the Docker composition are the documented next hosting step for the processes. Neither limit changes the reminder rule.")
    p("Reminder text is generated when the command runs. It is not rewritten every minute. Dashboard countdowns are computed when the page is requested. The two can drift if the command is old, which Appendix 16 tells the demonstrator to avoid by running the command on the day. Charts follow the rows in the selected window. A window with one assignment looks sparse, as the captured reports figure does, and that sparseness is honest. Seeding more assignments would fill the chart and would not make the rule more true.")
    p("The official registration sheet is a project file, not a live link to a university registry. A number absent from that sheet cannot self-register. An administrator can create the account. That is the operational compromise between \"do not let strangers pick a role\" and \"the demonstration must still be able to add a person when the sheet is short.\" Password reset mail is the other compromise: the path exists, and it stays quiet until a mail password is supplied, so the viva does not depend on an external inbox.")

    h2("19.1 Browser and layout")
    p("The client was checked in a desktop-width window for the figures in Chapter 5. Bootstrap's grid is what the specification asked for when it required a layout that still works on a tablet and a phone. On a narrow window the sidebar stacks under the header instead of sitting beside the cards. The forms remain one column. The charts shrink with the card. An examiner with a projector should use a wide window so the four summary cards sit on one row, which is the layout the figures show. A narrow capture is still the same application.")
    p("The unsigned pages are centred cards. They do not use the sidebar, because there is no role yet. After login the shell is stable: the same links, the same sign-out control, the same place for the user's name. That stability is the usability requirement, NFR-02, in practice. A new screen should join the shell rather than invent a second navigation.")

    h2("19.2 Files and the media directory")
    p("Four kinds of file leave the database: avatars, assignment attachments, submission PDFs, and materials. Each is stored with a dated or typed folder under the media root, and the row stores the relative path. Downloads go back through the API or the media route so the browser can fetch them while the client is proxied to Django. A backup of the project that copies only the SQLite file will restore every title, deadline, grade, and reminder, and it will not restore the PDF bytes. Chapter 10 therefore treats the media folder as part of the move, not as an optional cache.")
    p("Submission PDFs are the strictest of the four. The view checks the extension or the content type and rejects anything else before it writes. That keeps the gradebook's \"open the file\" action predictable. It also means a student who has only a word-processor document must export a PDF first. The limit is deliberate and visible: the error says that only PDF files are allowed.")

    h2("19.3 Time zone")
    p("The project settings use the Asia/Karachi time zone and store aware timestamps. Deadlines entered in the client are interpreted in that zone. Hours remaining are a difference of timestamps, so the severity windows do not depend on how a particular browser formats a date. The cards format the deadline for display. The rule uses the timestamp. An examiner comparing a card with a wall clock should compare in the same zone. A machine set several hours away will still compute a correct difference, and it will display the local reading of that timestamp.")

def add_closing_note(h2, p, bullet, table):
    h2("Closing note for the examiners")
    p("The report is arranged so that it can be read in three passes. The abstract and Chapter 1 say what the problem is. Chapter 2 and the comparison table say why existing class tools were not enough. Chapters 4 and 5, with the screenshots, say what was built and how to recompute it. Chapters 10 and 11 say how to start it on another computer. The appendices hold the accounts, the routes, and the worked numbers. A question about a feature that the handbook promised and the screen does not show should land on the scope section or on the conclusion, where those differences are listed on purpose.")
    p("The authors of the submitted report are Aqsa Malik and Rida Zahra. The supervisor is Sir Qasim Niaz. The system an examiner starts from the copied folder is Assignment Reminder System, shown as Assignify. The database file beside the source is the class. The rule in Section 4.3 is the result.")

