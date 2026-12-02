"""SRS drawings from page 13 of the handbook, placed with the running system.

The handbook's earlier Moodle use-case and activity pages are before page 13.
Everything from the Moodle context diagram onward is included here, in the
chapter that discusses that system or that part of Assignify.
"""

from __future__ import annotations


def add_moodle_diagrams(p, img):
    p("The handbook records Moodle's shape in four drawings, beginning at page 13. They are placed here so the comparison is about the same picture the specification used. Assignify keeps the outer idea, people talking to one application that talks to stored data, and it does not keep a separate database for users, courses, quizzes, and grades.")
    img(
        "srs_moodle_dfd0.png",
        "Moodle context diagram from the SRS. Assignify collapses these stores into one database file.",
    )
    img(
        "srs_moodle_dfd1.png",
        "Moodle level-1 data flow from the SRS. The class tools are familiar; the reminder rule is not one of these processes.",
    )
    img(
        "srs_moodle_seq.png",
        "Moodle submission sequence from the SRS. Assignify uses the same login, course, and deadline checks, and then refuses a late PDF.",
    )
    img(
        "srs_moodle_arch.png",
        "Moodle architecture from the SRS. Assignify is the same three tiers, with React, Django, and SQLite or PostgreSQL.",
    )


def add_canvas_diagrams(p, img):
    p("Canvas is drawn in the handbook as a full course platform. The six drawings below are the ones that start after the Moodle set. The activity drawing is the useful one for this project: a deadline check and a file-format check sit on the path to submit. Assignify keeps both checks and makes the format check specific. Only a PDF is stored, and the clock is the server clock.")
    img(
        "srs_canvas_uc.png",
        "Canvas use-case diagram from the SRS. Assignify keeps submit, grade, and discuss, inside one class.",
    )
    img(
        "srs_canvas_act.png",
        "Canvas submission activity from the SRS. A failed deadline or a bad file ends the path; Assignify does the same for a late or non-PDF upload.",
    )
    img(
        "srs_canvas_dfd0.png",
        "Canvas context diagram from the SRS. The institution and the vendor cloud are outside the scope of this FYDP.",
    )
    img(
        "srs_canvas_dfd1.png",
        "Canvas level-1 data flow from the SRS. Course analytics here are institutional; Assignify charts one student's week.",
    )
    img(
        "srs_canvas_seq.png",
        "Canvas sequence from the SRS. The browser never opens the database; Assignify follows that rule.",
    )
    img(
        "srs_canvas_arch.png",
        "Canvas architecture from the SRS. Assignify can be copied onto a USB drive; this deployment cannot.",
    )


def add_classroom_diagrams(p, img):
    p("Google Classroom is the nearest product, and its drawings are the last of the three existing systems. The join-code path in the use-case and sequence drawings is the path Assignify implemented. The notification path is not. Classroom notifies through Google. Assignify writes an in-application card whose colour is computed from hours left and priority.")
    img(
        "srs_gclass_uc.png",
        "Google Classroom use cases from the SRS. The class code is the idea that became the six-character join code.",
    )
    img(
        "srs_gclass_act.png",
        "Google Classroom activity from the SRS. Turn-in depends on Drive; Assignify stores the PDF on the project machine.",
    )
    img(
        "srs_gclass_dfd0.png",
        "Google Classroom context diagram from the SRS. There is no separate reminder process in this picture.",
    )
    img(
        "srs_gclass_dfd1.png",
        "Google Classroom level-1 data flow from the SRS. Materials, coursework, and grades match the class tabs.",
    )
    img(
        "srs_gclass_seq.png",
        "Google Classroom sequence from the SRS. Join, then coursework, then a file. Assignify adds the estimate and the severity card.",
    )
    img(
        "srs_gclass_arch.png",
        "Google Classroom architecture from the SRS. The data live in Google's services, which the viva copy does not require.",
    )


def add_structure_diagrams(p, img):
    p("The handbook's proposed context diagram, level-1 diagram, and architecture are the design this implementation followed. The context is a student, a teacher, and the system. The level-1 diagram separates assignment handling, reminders, and estimates. The architecture is a browser, an application, and a database. The built names are React, Django REST Framework, and SQLite, with PostgreSQL available under Docker. An administrator was added after these drawings, on a separate sign-in page, because departments and subjects are a catalogue rather than a teacher's private notes.")
    img(
        "srs_ars_dfd0.png",
        "Proposed context diagram from the SRS. The running API is this single system, not a connector to Moodle or Classroom.",
    )
    img(
        "srs_ars_dfd1.png",
        "Proposed level-1 data flow from the SRS. Publish, estimate, remind, and submit are separate steps in the code as well.",
    )
    img(
        "srs_ars_arch.png",
        "Proposed architecture from the SRS. The client calls /api, Django checks the token and the role, and the ORM writes the row.",
    )


def add_data_diagrams(p, img):
    p("The entity diagram and the extended diagram are the handbook's data design. Four records do the distinguishing work: user, assignment, the student row, and the reminder. The implementation keeps that centre and adds what a class page needs. A class has a join code, a subject, a department, and weights. The student row stores estimated hours and the student's adjusted hours. A reminder log stores the student row and the severity so the same card is not written twice. A submission is a separate record from the student row, which is why a file can be refused without losing the task. Passwords are stored as PBKDF2 hashes, not as the plain string the diagram's password attribute might suggest to a reader.")
    img(
        "srs_ars_erd.png",
        "Proposed entity diagram from the SRS. Priority and severity live on the student row and the reminder, which is the centre of the schema.",
    )
    img(
        "srs_ars_eerd.png",
        "Proposed extended entity diagram from the SRS. The built schema adds the class, the enrolment, the submission file, and the reminder log.",
    )


def add_behaviour_diagrams(p, img):
    p("The handbook's use-case drawing names three actors: student, teacher, and the system. The student is shown setting priority. The running system does not do that. The teacher sets priority and status, so the class shares one reading of urgency. The student still views the dashboard, the assignments, the reminders, and the estimate, and the student may store an adjusted number of hours. The system still generates reminders and calculates the estimate. Login is shared. The administrator is a fourth actor, absent from this drawing, and is specified in the table under it.")
    img(
        "srs_ars_uc.png",
        "Proposed use-case diagram from the SRS. Set Priority Level is a teacher action in the build; the student filters and sorts by it.",
    )
    img(
        "srs_ars_act.png",
        "Proposed activity diagram from the SRS. The built path adds a PDF check, a fifteen-minute lockout, and a duplicate-reminder stop.",
    )


def add_refined_use_cases(h2, p, table):
    h2("4.8.1 Use cases as the system behaves")
    p("Each row below is the handbook case rewritten against the code an examiner can run. The actor is the one the server accepts. Where the drawing and the server disagree, the server is the one this report defends.")
    table(
        "Primary use cases, refined to the running system",
        ["ID", "Use case", "Actor", "What the system does"],
        [
            ["UC-01", "Register", "Student or teacher", "Looks up the official number, stores a hash, returns a token. A public form cannot create an administrator."],
            ["UC-02", "Sign in", "Any role", "Issues a 24-hour token. Five failures lock the account for fifteen minutes. Administrators use a separate page."],
            ["UC-03", "Create a class", "Teacher", "Saves the class and a six-character join code. A student who calls this route is refused."],
            ["UC-04", "Join by code", "Student", "Enrols once. A second join does not create a second enrolment. An unknown code does nothing."],
            ["UC-05", "Publish work", "Teacher", "Creates the assignment and one student row per enrolment, with an estimate of at least one hour unless the teacher typed a time."],
            ["UC-06", "Set priority", "Teacher", "Stores high, medium, or low on the student row. A student patch of the same field is rejected."],
            ["UC-07", "Adjust the estimate", "Student", "Stores adjusted hours. The card shows that number, and a later edit of the assignment does not wipe it."],
            ["UC-08", "Submit", "Student", "Stores a PDF before the deadline and marks the row submitted. A late upload, an empty upload, or a non-PDF is refused and nothing is written."],
            ["UC-09", "Remind", "System", "Within 24 hours the severity is high, within three days medium, within seven days low. High priority lifts the level by one step, never above high. The same severity is not stored twice. Past the deadline, unfinished work is overdue."],
            ["UC-10", "Read a reminder", "Student", "Lists cards with the colour of the stored severity. Marking a card read does not delete the log that blocked the duplicate."],
            ["UC-11", "Sit a quiz", "Teacher, then student", "The teacher writes the quiz. The student starts an attempt inside the window. Objective items are scored by the server."],
            ["UC-12", "Open the gradebook", "Teacher", "Combines assignment and quiz averages by the class weights. The default is 60 and 40. A missing part is omitted, not treated as zero."],
            ["UC-13", "Post class material", "Teacher", "Adds an announcement, a forum topic, or a file. Enrolled students can read them. A material download increments its count."],
            ["UC-14", "Open reports", "Student or teacher", "Shows the weekly or monthly window and can download the PDF of that window."],
            ["UC-15", "Keep the catalogue", "Administrator", "Creates users, departments, and subjects. The last active administrator cannot be removed."],
        ],
    )
    p("The main success scenario ties UC-05, UC-06, UC-09, and UC-08 together. The teacher publishes work due inside a day and marks the row high. Reminder generation writes one high card. The student sees the red edge, the countdown, and the estimate, and submits a PDF. After the deadline the same upload is refused. A row that was never submitted is overdue. That is the scenario the tests lock, and the scenario Chapter 5 shows on the screens.")


def add_wireframes(p, img):
    p("The handbook ends its design with eight wireframes. They are the screens Chapter 5 later photographs. The built sign-in page is a split card rather than the single form in the first wireframe, and it adds the administrator page. The student dashboard is counts and cards. The teacher creates an assignment on its own route; the running form does not offer a late-submission switch, and the notification toggles in the wireframe are not how reminders are produced. Reminders are generated by the rule, not by a checkbox. The profile wireframe's settings became the profile page: name, password, and the mail preference.")
    img("srs_wf_login.png", "SRS wireframe WF-01, login and registration. The built page is Figure 1 in Chapter 5.")
    img("srs_wf_student.png", "SRS wireframe WF-02, student dashboard. The built page is the four counts and the assignment cards.")
    img("srs_wf_teacher.png", "SRS wireframe WF-03, teacher dashboard. The built home is the workload view of the classes that teacher owns.")
    img("srs_wf_create.png", "SRS wireframe WF-04, create assignment. The built form takes a title, a deadline, a description, and optional suggested hours.")
    img("srs_wf_detail.png", "SRS wireframe WF-05, assignment detail. Priority on the built card is read by the student and written by the teacher.")
    img("srs_wf_remind.png", "SRS wireframe WF-06, reminders. The built list uses a red, yellow, or green edge for the stored severity.")
    img("srs_wf_reports.png", "SRS wireframe WF-07, reports. The built page is weekly or monthly, with a PDF download.")
    img("srs_wf_profile.png", "SRS wireframe WF-08, profile. The built page edits the name, the password, and whether mail may be sent.")


def add_test_cases(h2, p, table):
    h2("15.4 Test cases")
    p("The cases below are the ones a reader can repeat from the demonstration accounts, or recognise in the automated suite. The accounts are admin@ars.edu, teacher@ars.edu, and student@ars.edu, with the passwords in Appendix 8.2. A case passes when the server's decision matches the result column. The client may shorten the sentence. It may not store the row the server refused.")
    table(
        "Account and access test cases",
        ["ID", "Case", "Result"],
        [
            ["T-01", "Look up a registration number that is on the official list", "The name, email, and role are returned"],
            ["T-02", "Look up a number that is on neither list", "No account is created"],
            ["T-03", "Register a listed student, then register that number again", "The first call returns a token; the second is rejected"],
            ["T-04", "Register while asking the public form for the administrator role", "The role is not granted"],
            ["T-05", "Sign in as the student on the student page", "A token is returned and the home page is the student dashboard"],
            ["T-06", "Sign in as the student on the administrator page", "The session is cleared. That page is for administrators"],
            ["T-07", "Enter the wrong password five times", "The account locks for fifteen minutes, including a later correct password"],
            ["T-08", "Call the user list with a student token", "Forbidden"],
            ["T-09", "Call the user list with the administrator token", "The users are returned, with their roles"],
            ["T-10", "Deactivate or demote the only active administrator", "Refused"],
        ],
    )
    table(
        "Class, assignment, and reminder test cases",
        ["ID", "Case", "Result"],
        [
            ["T-11", "Teacher creates a class", "A six-character join code is stored. The teacher is the owner"],
            ["T-12", "Student joins with that code, then joins again", "One enrolment. The second call does not duplicate it"],
            ["T-13", "Student joins with a wrong code", "No enrolment"],
            ["T-14", "Teacher publishes an assignment to a class with one student", "One student row, with an estimate"],
            ["T-15", "The assignment is created with a suggested time of six hours", "The row stores six. The word formula is not used"],
            ["T-16", "Student tries to publish an assignment", "Forbidden, and no assignment row appears"],
            ["T-17", "Student sets adjusted hours to 3.5", "The card's effective hours are 3.5"],
            ["T-18", "Student tries to set priority to high", "Rejected. The teacher still owns priority"],
            ["T-19", "Teacher sets that row to high", "The stored priority is high, and a later reminder can be lifted"],
            ["T-20", "Submit one PDF before the deadline", "The row becomes submitted and the file is stored"],
            ["T-21", "Submit with no file, or with a file that is not a PDF", "Refused, and the file count does not change"],
            ["T-22", "Submit after the deadline", "Refused, including when a late flag exists on the model"],
            ["T-23", "Work due in 20 hours, priority medium, reminders run", "One high-severity card"],
            ["T-24", "Work due in 50 hours, priority high, reminders run", "Base severity medium, stored severity high"],
            ["T-25", "Work due in 100 hours, priority low, reminders run", "One low-severity card"],
            ["T-26", "Work due in 200 hours, reminders run", "No card"],
            ["T-27", "The same open row is reminded a second time at the same severity", "No second card and no second log row"],
            ["T-28", "The deadline has passed and the row is not submitted", "The status becomes overdue"],
            ["T-29", "The deadline has passed and the row is already submitted", "The status is not rewritten as overdue"],
        ],
    )
    table(
        "Quiz, gradebook, and class-tool test cases",
        ["ID", "Case", "Result"],
        [
            ["T-30", "Teacher creates a quiz with one correct choice", "The quiz is stored on that class"],
            ["T-31", "An enrolled student submits the correct choice", "The attempt score matches the automatic mark"],
            ["T-32", "A student who is not enrolled starts the quiz", "Refused"],
            ["T-33", "Gradebook with assignment marks 70 and 90, and a quiz mark of 50, weights 60 and 40", "The course result is 68"],
            ["T-34", "Gradebook when no quiz has been taken", "The assignment average is reported. A zero quiz is not invented"],
            ["T-35", "Teacher downloads the gradebook as CSV and as PDF", "Both files are produced for that class"],
            ["T-36", "Teacher posts an announcement", "The enrolled student receives a notification"],
            ["T-37", "Student downloads a material", "The download count increases by one"],
            ["T-38", "More than five files are attached to one assignment", "The assignment files are refused"],
            ["T-39", "A grade is entered before any submission", "Refused"],
        ],
    )
    p("T-23 to T-29 are the cases that define the project. They can be recomputed with a clock and a priority, which is why they are listed with hours rather than only with a screen name. T-33 is the gradebook arithmetic of Chapter 28, stated as a test so the 60 and 40 on the class page have a number attached. The suite that was run for this submission exercises these decisions. A manual pass uses the seeded class, one deadline inside a day, and one reminder command.")
