"""Further specification-backed chapters for the FYDP-II report."""


def add_comparison(h2, p, bullet, table):
    h2("Feature-by-feature reading of the comparison")
    p("Table 2 compressed the handbook's comparison into one grid. A grid is the right summary and a poor explanation. This chapter takes each row and says what the mark means for Assignify, using only behaviour the source and the screens can support. The point of the double mark in the handbook was not that Moodle cannot store a date. The point was that the proposed system would treat priority, severity, and an estimate as the product rather than as a setting buried in a larger platform.")

    h2("21.1 Registration, login, and roles")
    p("All four systems identify a person before they show coursework. Moodle and Canvas do it as an institutional account, often with a directory. Classroom does it as a Google account. Assignify does it as an email plus a password, after a registration number has selected the role from the official sheet. The shared mark in the table is fair. The difference is portability. Assignify's user row travels inside the SQLite file. There is no directory server to point at when the folder is copied to another PC.")
    p("Role-based access is also shared, and it is implemented more strictly here than a menu that hides a link. The server refuses a student who creates an assignment, a student who lists users, and a visitor who tries to register as an administrator. The handbook asked for two roles. The build added the administrator because departments and subjects are not one teacher's private data. That addition does not weaken the student and teacher split. It gives the catalogue a owner.")

    h2("21.2 Creating, editing, and submitting coursework")
    p("Creating an assignment is the ordinary half of every system in the table. Assignify asks for a title, a description, a deadline, an optional suggested time, and up to five attachments, then writes a personal row for every student already enrolled. Editing writes a change log. Deleting writes the log before the row disappears, and keeps the title in the log so the history can still be read. Those are the handbook's create, edit, and delete requirements, with an audit line the wireframe did not draw.")
    p("Submission is deliberately narrower than Classroom's Drive upload or Moodle's file picker. The student sends a PDF. The server rejects any other type and rejects the call entirely once the deadline has passed, without saving a partial file. Grading happens after a successful submission: a numeric mark within the maximum, a feedback sentence, and the identity of the grader. The gradebook then folds graded assignments together with quiz scores. A system that only stored a date would not need this path. A class demonstration does.")

    h2("21.3 Deadlines, overdue work, and the features that are the centre")
    p("Deadline tracking and overdue indication are marked yes for every column because every serious class tool can say that a date has passed. Assignify's version refuses the late file and sets the status overdue when the work is neither submitted nor completed. That is stronger than a label, and it is still the shared feature, not the distinctive one.")
    p("Priority sorting is the first distinctive row. The student dashboard says that high-priority work stays at the top, and the filter can show one priority alone. The teacher sets the priority so the class shares one reading of what is urgent. Moodle, Canvas, and Classroom can sort by date. They do not put a student-visible high, medium, or low badge at the centre of the home page and then feed that badge into the reminder colour.")
    p("Severity from time remaining is the second distinctive row. Twenty-four hours, three days, and seven days are constants in the reminder function, not colours chosen in a stylesheet. High priority lifts the result by one step. The reminders screen prints the colour rule in the heading so the student does not have to remember it. A second run in the same window does not create a second card. That combination is what the handbook meant by urgency-based reminders and by severity levels.")
    p("The countdown is the third distinctive row. The dashboard and the assignments page both print hours left, computed when the page is loaded. The calendar on the assignments page shows the same deadline as a day in the month. A student can therefore see \"15 hours left\" and \"due today\" without opening a separate calendar product. The handbook called these countdown alerts. The build put them on the card rather than in a notification only.")
    p("The hour estimate is the fourth distinctive row. It is a rule on words, attachments, and days, replaced when the teacher types a number, and replaced again for display when the student types an adjustment. The card prints the effective number beside the countdown. No column in the other three products publishes that number as part of the assignment row. The handbook marked time-estimation suggestions and workload support for that reason. Workload support, in the build, is the estimate plus the teacher's view of who has submitted, not a separate scheduling product.")

    h2("21.4 Charts, monitoring, and the file database")
    p("Weekly and monthly charts exist in campus platforms and in Assignify. The Assignify charts are small on purpose: due, completed, and overdue in the window, and a split by subject, plus the completion rate and the quizzes taken. They use the same rows as the dashboard. They can be downloaded as a PDF. They are not an institutional analytics warehouse, and the report does not call them one.")
    p("The handbook's phrase \"real-time assignment monitoring\" is met by loading current rows on each visit and by running reminder generation against the clock. The page does not open a socket. A teacher who refreshes the class sees the status the database holds, including submitted and overdue. That is monitoring enough for a class, and it stays honest about what \"real time\" costs.")
    p("The last distinctive property is not a row the handbook drew as a feature of the algorithm. It is the database file. Moodle, Canvas, and Classroom are hosted. Assignify's submitted copy is backend/db.sqlite3. Chapter 10 is the procedure. The comparison table marks that row \"yes\" only for Assignify because that is the property an examiner can test by copying a folder.")

def add_screen_guide(h2, p, bullet, table):
    h2("Screen guide")
    p("Chapter 5 showed the screens. This chapter says what each control does, in the order a new user meets them. It is the operating detail behind the user guide, written so a reader can sit at the keyboard without guessing which badge is priority and which edge is severity.")

    h2("22.1 Unsigned screens")
    p("The student and teacher sign-in card has two text fields, email and password, both required. Forgot password opens the reset request. Create account opens registration. Sign in posts the pair and, on success, stores the tokens and opens the role home. Administrator sign in leaves this card. The administrator card repeats email and password, labels the action Sign in as admin, and links back to the student and teacher card. Registration asks for the registration number first, so the name and role can be filled from the sheet, and then asks for the password. The reset page asks for the new password only when the link has supplied the user identifier and the token.")
    p("Errors stay on the card. A wrong password does not navigate. A locked account does not navigate. An unknown registration number does not create a half-finished user. The teal panel does not change with the error. It keeps the university name and the one-line purpose, so the unsigned page still says what the system is while the form says what went wrong.")

    h2("22.2 Student shell")
    p("After login the sidebar lists Dashboard, My classes, Assignments, Reminders, Reports, and Profile, and it ends with the student's name, the word Student, and Log out. Reminders shows a numeric badge when any notification is unread. The badge is not the number of assignments. Log out clears the tokens and returns to the sign-in card. The main column scrolls independently of the sidebar on a tall page, which matters on reports where the subject chart sits below the deadline chart.")
    p("Dashboard controls are the three filters and the cards. All priorities, high, medium, and low restrict the list. All statuses, assigned, in progress, completed, and overdue restrict it again. The subject box matches the subject name as the student types. View all deadlines jumps to the assignments page. Each assignment card is itself a link to the detail. The detail is where a PDF is submitted and where adjusted hours are saved.")
    p("Assignments adds the class filter, the deadline filter, and the month calendar. The deadline filter offers overdue, within 24 hours, within three days, and within seven days, which are the same windows as the reminder rule, plus the overdue state. The calendar moves by month. The day that is today is marked. Cards under the calendar are grouped by due today or by a later heading when the data requires it. The hours left, the due timestamp, and the estimate are repeated so the student does not have to open every card to plan the day.")
    p("Reminders lists cards. Mark all read clears every unread flag. Mark read clears one. The coloured edge and the small severity label agree with each other. The sentence in the card is the stored notification body. Reports offers Weekly or Monthly and Download PDF. The PDF uses the window currently selected. Changing the window and then downloading is the way to obtain the other report. Profile edits the name and the password and the mail switch. The mail switch does nothing visible while SMTP is empty, and it is still the control the specification's communication preference needed.")

    h2("22.3 Class page")
    p("My classes is a code field and a Join button above the cards the student already belongs to. A card shows the class name, the subject, the department code and name, the student count, and the assignment count, and an Open link. Inside the class, Leave class is the destructive action and is drawn in red so it is not confused with a tab. The tabs are Overview, Materials, Assignments, Quizzes, Forum, Announcements, and Grades. Overview shows the weight sentence, the section list, and the enrolled names and emails. The other tabs list the objects the teacher has published. A student reads them. A teacher, on the same tabs, sees the controls to add.")
    p("The enrolment table is not a grading table. It answers \"who is in the room\". Grades are the last tab, and they use the weights from the overview. A student who leaves the class loses the enrolment and therefore the personal rows that depended on being in the class. The demonstration should not press Leave class unless the point is to show that control.")

    h2("22.4 Teacher controls the student does not have")
    p("The teacher shell uses the same sidebar pattern and opens on workload rather than on a personal queue. Creating a class asks for the name, the subject, and the optional dates and weights. The join code appears after the save and can be read to the room. Creating an assignment asks for the title, the description, the deadline, the suggested hours, the maximum score, and the files. Setting priority and status is a teacher action on the student row. Grading is a teacher action on a submission that exists. Quiz authoring, materials, and announcements are teacher actions on the class tabs. None of these controls appear as working actions for the seeded student, which is the role split a demonstrator can show by signing in as each account in turn.")

    h2("22.5 Administrator controls")
    p("The administrator shell lists users, departments, and subjects. A user row shows the email, the name, the role, and whether the account is active. Editing a user can correct a role or set a password when mail is down. Departments and subjects are ordinary catalogue forms: a name, a code, and, for a subject, the department it belongs to. Deleting a department that still has subjects is blocked by the database relationship, which is the integrity rule from the handbook expressed as a foreign key rather than as a warning paragraph. The demonstrator should create a spare department if they want to show a delete, and should leave the seeded Computer Science department in place.")

def add_request_path(h2, p, bullet, table):
    h2("Request path of the main scenario")
    p("This chapter follows one assignment from publication to a red reminder and a refused late upload, naming the API areas involved. It is the sequence a diagram would draw, written so it can be checked against the route list in the appendix. Tokens are omitted from the prose. Every call after login sends the access token.")

    h2("23.1 Publish")
    p("The teacher is already signed in. The client posts the assignment to the teacher assignment route, including the class, the title, the description, the deadline, and any suggested hours. The server checks that the caller is a teacher of that class. It writes the assignment. It reads the enrolments. For each student it writes a student row with the default priority medium, the status assigned, and the estimated hours from the rule. It writes a change log line of type created. The response returns the assignment. The teacher's list refreshes. A student who is already enrolled will see the card on the next load of the dashboard, without a separate \"assign to student\" click.")

    h2("23.2 Set priority and generate the reminder")
    p("The teacher patches the student row's manage route with priority high. The server checks the teacher role and stores the priority. The student cannot make this call successfully, which the test suite asserts. Someone then calls the reminder run route, or runs the management command, which is the same function. The function marks overdue rows first. For the new row it computes hours remaining. Inside twenty-four hours the base severity is high, and high priority leaves it high. The log does not yet contain that pair, so a notification is inserted for the student. The body names the assignment, the subject, the due time, the hours remaining, and the priority. The student's next visit to Reminders shows one card and a badge of one.")

    h2("23.3 Submit, or refuse")
    p("Before the deadline the student posts a PDF to the submit route for that row. The server checks the student, the ownership of the row, the PDF type, and the clock. It writes the submission and the file, and it sets the status to submitted. After the deadline the same post is refused. The file is not stored. If the status was still assigned when the clock passed, the next reminder run sets it to overdue and does not also create a future-severity card, because a past deadline returns no severity. If the status is already submitted, overdue marking leaves it. The dashboard then shows submitted or overdue according to that fact, and the reports chart can count the row in the matching series.")

    h2("23.4 Read the report")
    p("The student opens reports. The client requests the analytics route with the weekly or monthly period. The server counts rows whose deadlines fall in the window and returns the totals and the series. The client draws the line chart and the subject chart. Download PDF requests the PDF route for the same period and saves the file. The numbers on the PDF and the numbers on the page come from the same counts. A quiz attempt, if one has been submitted, increments the quizzes-taken figure without changing the assignment completion rate, because the two series are different objects.")

def add_quality(h2, p, bullet, table):
    h2("Quality scenarios")
    p("Non-functional requirements become real when they are phrased as scenarios with a stimulus and a response. The handbook listed twelve. The scenarios below are the ones this project can demonstrate on the laboratory copy. They are not load-test certificates.")

    h2("24.1 Security scenario")
    p("Stimulus: a student copies an administrator request from the browser tools and sends it with the student token. Response: the server refuses. Stimulus: the same student submits the correct password after five failures inside the lock window. Response: the server refuses until the lock time. Stimulus: the database file is opened in an editor. Response: the password column is a hash string, not the demonstration password. These three stimuli cover NFR-01 without requiring a penetration test.")

    h2("24.2 Usability and layout scenarios")
    p("Stimulus: a new student is asked to find what is due tonight, without a tour. Response: the dashboard's due-in-24-hours count and the card's hours-left line answer the question, and the reminders badge answers whether a card has been raised. Stimulus: the window is narrowed. Response: the sidebar stacks and the cards remain readable. Stimulus: the student uses Edge rather than Chrome. Response: the same React build runs. These cover NFR-02, NFR-06, and NFR-07 at demonstration scale.")

    h2("24.3 Recovery and portability scenarios")
    p("Stimulus: the database file is copied to a USB drive after the server is stopped, and the folder is opened on another PC that has Python and Node installed. Response: after the environment file, the virtual environment, and the package installs, the same classes appear. Stimulus: only the database file is copied and the media folder is left behind. Response: titles and deadlines appear, and a material download fails because the bytes are absent. Stimulus: the seed command is run on a file that already has the demonstration users. Response: the three demonstration passwords return to the documented values, and a separately registered student is not deleted. These cover NFR-05 and NFR-12, and they warn the operator about the two easy mistakes.")

    h2("24.4 Integrity and reminder timing")
    p("Stimulus: join is clicked twice. Response: one enrolment. Stimulus: reminder generation is run twice. Response: one card for that severity. Stimulus: a late PDF is posted. Response: no file row. Stimulus: the operator runs reminder generation an hour after the last run. Response: severities are recomputed from the new clock, and a card whose severity has not changed is not duplicated. The delay is the operator's interval, which is the honest reading of NFR-10 on a machine that is not running the optional scheduler.")

def add_source_map(h2, p, bullet, table):
    h2("Source map")
    p("An examiner who wants to see the rule rather than the screenshot can open a small number of files. This map names them in project language. It is not a line-by-line listing.")
    table(
        "Where the main behaviour lives",
        ["Concern", "Place in the project"],
        [
            ["Password hash, roles, lockout", "Accounts application, user model and login view"],
            ["Registration sheet lookup", "Accounts registration path"],
            ["Join code and weights", "Classrooms application, class model"],
            ["Hour estimate and overdue status", "Assignments services"],
            ["Late PDF refusal", "Assignment submit view"],
            ["Priority owned by the teacher", "Student-row update and manage views"],
            ["Severity and duplicate log", "Notifications services"],
            ["Charts and PDF report", "Analytics application"],
            ["Quiz scoring", "Quizzes application"],
            ["Weighted result", "Gradebook application"],
            ["Materials and download count", "Content application"],
            ["Announcements and forum", "Communication application"],
            ["Demonstration data", "Seed command"],
            ["Database file", "backend/db.sqlite3 when SQLite is selected"],
        ],
    )
    p("The estimate function is the one that returns the teacher's number when it is present and otherwise combines words, attachments, and capped days, with a floor of one hour. The severity function is the one that returns nothing when the deadline has passed or is beyond seven days, and otherwise maps the three windows and applies the high-priority lift. The reminder generator calls overdue marking first and then writes a notification only when the log does not already hold that row and that severity. Reading those three functions is enough to defend the centre of the project. The views around them check roles and shapes.")

def add_risks(h2, p, bullet, table):
    h2("Risks, assumptions, and how they were handled")
    p("Every student project carries assumptions that the report should state before an examiner states them. The assumptions below were accepted so the demonstration would stay inside one folder. Each one has a consequence and a place where the consequence is visible.")
    bullet("The official sheet is a file the project can read, not a live registry. An absent number cannot self-register, and an administrator can create the person.")
    bullet("Mail may be unconfigured. Password reset and announcement mail then do nothing, and in-app reminders still appear.")
    bullet("The laboratory clock is honest. A machine with a wrong clock will compute a wrong window, because the rule trusts the operating system time.")
    bullet("The demonstration has few users. SQLite is appropriate. A public multi-writer deployment should move to the PostgreSQL composition instead of pretending the file will serve a campus.")
    bullet("Students export PDF. Other formats are refused so the stored submission is one kind of file.")
    bullet("Priority is a teacher judgement. The system does not infer priority from the text of the assignment.")
    bullet("The hour estimate is not a prediction of a named student. It is a planning number the student may replace.")
    bullet("Charts describe the rows in the database. They do not describe a term's cohort beyond what was seeded or typed.")
    p("The risks that follow from those assumptions are operational rather than theoretical. The largest operational risk on the day of the viva is a stale reminder sentence, handled by running reminder generation that morning. The next is a database copied while the server is still writing, handled by stopping the server first. The next is a media folder left behind, handled by copying it with the file. The next is running the seed command on a carefully prepared database and watching the three demonstration passwords change, handled by reading Chapter 10 before typing the command. None of these risks changes the rule. All of them can spoil a demonstration that did not read the deployment chapter.")

def add_acceptance(h2, p, bullet, table):
    h2("Acceptance checklist")
    p("The checklist is the shortest path through the objectives in Chapter 1. An examiner can tick it from the running system. It is the acceptance test the handbook asked for, written as actions rather than as a signed form. A tick means the action produced the result in the third column on the laboratory copy.")
    table(
        "Acceptance checklist",
        ["Step", "Action", "Expected result"],
        [
            ["1", "Register with a known number", "Account and tokens, role from the sheet"],
            ["2", "Fail login five times", "Lock for fifteen minutes"],
            ["3", "Teacher creates a class", "A six-character join code"],
            ["4", "Student joins once, then again", "One enrolment"],
            ["5", "Teacher publishes an assignment", "One row per enrolled student"],
            ["6", "Open the student dashboard", "Countdown, priority, estimate"],
            ["7", "Run reminder generation", "One coloured card inside the window"],
            ["8", "Run it again", "No duplicate card"],
            ["9", "Submit a PDF before the deadline", "Status becomes submitted"],
            ["10", "Submit after the deadline", "Refusal, no file stored"],
            ["11", "Open reports", "Counts and a chart, PDF downloads"],
            ["12", "Sign in as administrator", "Users, departments, and subjects"],
            ["13", "Copy the database file", "The same class opens on another PC"],
        ],
    )
    p("Steps 6, 7, and 8 are the project. Steps 1 to 5 make a class exist so those three steps have something to show. Steps 9 and 10 prove the deadline is enforced. Step 11 proves the handbook's report wireframe. Step 12 proves the administrator addition. Step 13 proves the portability claim that separates Assignify from the hosted tools in Chapter 2. A demonstration that completes this list has shown the FYDP-II result even if it never opens a secondary screen such as the forum.")

def add_gradebook_notes(h2, p, bullet, table):
    h2("Worked gradebook and quiz notes")
    p("The gradebook deserves one numerical walk-through because the class page shows 60 and 40 and an examiner may ask where a course mark comes from. Take a student with two graded assignments, marked 70 and 90, and one quiz marked 50. The assignment average is 80. The quiz average is 50. The course result is 0.6 times 80 plus 0.4 times 50, which is 48 plus 20, which is 68. If the quiz had not been taken, the implementation does not invent a zero quiz. The assignment average is what the gradebook can defend, and the weight sentence on the class still tells the reader what will happen when a quiz score appears.")
    p("A quiz mark itself comes from the attempt. A multiple-choice question with one correct choice scores when the submitted choice is that one. A quiz with several such questions sums the automatic marks. The teacher can still review the attempt. The open and close times and the duration bound when the attempt may be submitted. An attempt outside the window is not a second way to dodge an assignment deadline. The two clocks are different objects: the assignment deadline gates the PDF, and the quiz window gates the attempt.")
    p("Neither clock changes the reminder rule. A quiz does not currently raise a red card through the assignment severity function. Assignment reminders remain the centre. The reports page counts quizzes taken so the class can see that the quiz happened. Extending severity to quizzes would be a future change, and it would need its own window so a short quiz duration is not mistaken for a week-long assignment.")

def add_outline_note(h2, p, bullet, table):
    h2("How the chapters answer the department outline")
    p("The department final-report outline asks for an introduction, a literature review, a methodology, a system design, results and discussion, a conclusion, references, and the practical appendices a reader needs to run the work. This report follows that outline and then continues, because the handbook's comparison, modules, requirements, and wireframes needed room of their own. Chapter 1 is the introduction, with background, problem, objectives, scope, and significance. Chapter 2 is the literature review and the gap. Chapter 3 is the methodology, including the stack and the test approach. Chapter 4 is the system design, including requirements, rules, architecture, data, and interface. Chapter 5 is the results, with the screenshots. Chapter 6 is the conclusion. References follow the conclusion. Appendix A holds the operation notes, Appendix B the data dictionary, Appendix C the test evidence, Appendix D the deployment and user guide, Appendix E the source index, and Appendix F the further design notes.")
    p("Those appendices are the expansion a reader of the handbook still needs: traceability, the viva walkthrough, the test catalogue, the error catalogue, deployment, the user guide, the source map, module specifications, security, and the relation to the handbook. They do not introduce a second product. They slow down the claims of the earlier chapters until each claim has a stimulus, a stored field, or a screen.")
    p("The formatting of the whole document follows the instruction given for this submission. The typeface is Times New Roman. Chapter titles are 16 point, bold, and centred. Section headings are 14 point and bold. Body text is 12 point, justified, at one-and-a-half line spacing, with space after each paragraph. Captions of figures and tables are 10 point, bold, and centred. The page is A4 with one-inch margins. The cover is unnumbered. The title page, declaration, abstract, acknowledgements, contents, lists, and abbreviations use bottom-centred Roman numerals. The chapters use Arabic numerals, starting again at 1. Every page after the cover has the same italic header: Assignify on the right, with a thin line under the header. The footer is the page number alone.")

    h2("29.1 Where the handbook drawings sit")
    p("The handbook's drawings from page 13 onward are in this report, in the chapter that discusses them. Moodle's context diagram, level-1 flow, sequence, and architecture are in Section 2.2. Canvas is in Section 2.3. Google Classroom is in Section 2.4. The proposed context diagram, level-1 flow, and architecture are in Section 4.6. The entity diagrams are in Section 4.7. The use-case and activity drawings are in Section 4.8, followed by the use-case table rewritten for the running system. The eight wireframes are in Section 4.9. Chapter 5 then shows the same screens after they were built. Chapter 15 states the test cases that lock the differences: the teacher owns priority, a late or non-PDF upload is refused, and a repeated reminder at the same severity adds nothing.")
    p("A drawing is evidence of what was asked. A screenshot and a test case are evidence of what was delivered. Where they differ, the caption and the use-case table say so. The specification remains the FYDP-I document. This report is the account of the system on the USB drive.")

