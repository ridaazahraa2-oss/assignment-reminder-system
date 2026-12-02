"""Write every ARS report the department templates ask for.

    .venv\\Scripts\\python.exe docs\\fydp\\build_all_reports.py
"""

from __future__ import annotations

import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from build_final_report import (  # noqa: E402
    B,
    H,
    P,
    T,
    build_docx,
    build_pdf,
)

OUT = Path(__file__).resolve().parents[2] / "submission"
DOWNLOADS = Path(r"c:\Users\ridaa\Downloads")

from thesis_content import THESIS

PROJECT = [
    ("cover",),
    H(1, "Abstract"),
    P("This project report presents the Assignment Reminder System, written for the BS Computer Science final year. The system orders a student's pending work by priority and by a rule-based estimate, and it raises a colour-coded reminder as the deadline approaches. The report follows the department writing guide: introduction, background, specification and design, implementation, results and evaluation, future work, conclusions, reflection, and references."),
    H(1, "1. Introduction"),
    P("The project integrates the design and implementation skills of the degree in one web application. The problem is specific: students miss deadlines when every unfinished task looks the same. The product is software that a teacher and a student can run, not only a model. The group is Aqsa Malik, Kashaf Ishfaq, and Rida Zahra. The supervisor's name is written on the printed copy. The submission date is 19 October 2026."),
    P("The decisions in this report are justified at the point they are made. The estimate is a formula because a learned model could not be defended without a dataset. SQLite is the submitted database because an examiner can copy one file. PostgreSQL remains available in Docker so the same models are not tied to one engine."),
    H(1, "2. Background"),
    P("Moodle and similar learning sites already store courses, assignments, quizzes, forums, and grades. Google Classroom adds a class code. Those products are the background for the class half of ARS. They are not the platform ARS extends. ARS is a separate application whose own contribution is the personal priority, the hour estimate, and the severity windows of 24 hours, 3 days, and 7 days, with a one-step increase when the student marks the task high."),
    P("The technical background is a React interface, a Django REST API, and token authentication. The access token lasts 24 hours. Passwords are hashed. Five failed logins lock the account for 15 minutes."),
    H(1, "3. Specification and design"),
    P("The specification is the Software Requirements Specification submitted with the project. The actors are the student, the teacher, and the administrator. The main flows are register, sign in, open a class, join by code, publish an assignment, submit a file, run reminders, take a quiz, and read the gradebook. A student cannot publish an assignment. A late upload is rejected. The same reminder severity is not created twice."),
    P("The design is three tiers. Screens live in the browser. Rules live in Django service functions, in particular estimate_hours and compute_severity. Records live in relational tables. At the context level, the three roles talk only to ARS, and ARS talks to the database and the media folder. The gradebook weights default to 60 for assignments and 40 for quizzes, and a missing part is omitted rather than treated as zero."),
    H(1, "4. Implementation"),
    P("The API applications are accounts, classrooms, assignments, notifications, quizzes, gradebook, communication, content, and analytics. The interface routes match those areas: login, both dashboards, classes, assignments, quizzes, reminders, reports, profile, and the administrator screens for users, departments, and subjects. Publishing an assignment fans out one row per enrolment. The reminder command marks overdue work and then writes at most one new notification per open row."),
    P("Installation is documented in the README: copy the environment example, install the Python and Node dependencies, migrate, seed, and start the two development processes. The demonstration accounts are admin@ars.edu, teacher@ars.edu, and student@ars.edu."),
    H(1, "5. Results and evaluation"),
    P("On 18 October 2026 the command python manage.py test ran 23 tests and reported OK. Django's system check reported no issues. The tests lock the behaviour of registration, lockout, role checks, the join code, fan-out, the estimate, overdue status, the severity windows, de-duplication, late rejection, quiz marking, the gradebook, and material downloads. The seeded database holds the demonstration class, an assignment due in about twenty hours, a quiz, an announcement, and a course material."),
    P("What was not evaluated is a live course. There is no preference score and no claim that a pilot class adopted the system. Email delivery was not part of the test run. The reminder rule does not depend on it. The allow-late field is stored and is not used by the submit path. That discrepancy is recorded here so the evaluation matches the program."),
    H(1, "6. Future work"),
    B("A second reminder channel such as SMS, without changing the in-app rule."),
    B("A late policy that applies a penalty instead of always rejecting the file."),
    B("A calendar export of deadlines."),
    B("A pilot with one real class, which this project did not run."),
    H(1, "7. Conclusions"),
    P("The project delivers a class workspace in which urgency is a computed severity rather than a bare date. The teacher can form the class with a code. The student can order the work and submit it on time. The examiner can recompute the estimate and the reminder from the written rule and can run the system from the submitted source and database. That is the result of the project."),
    H(1, "8. Reflection"),
    P("The part of the work that should have been frozen first was the reminder rule and its tests. The class tools were necessary for a demonstration, and they consumed time that a pilot would have used. Keeping a diary of test failures would have made this chapter easier to write. The lesson for the next project is to treat the one defensible rule as the product, and to add surrounding screens only after that rule is already tested."),
    H(1, "References"),
    P("[1] IEEE Std 830-1998, IEEE Recommended Practice for Software Requirements Specifications."),
    P("[2] Django Software Foundation, Django documentation, https://docs.djangoproject.com/"),
    P("[3] Meta Open Source, React documentation, https://react.dev/"),
    P("[4] M. Jones, J. Bradley, and N. Sakimura, JSON Web Token (JWT), RFC 7519, 2015."),
    P("[5] Moodle HQ, Moodle documentation, https://docs.moodle.org/"),
]


def main():
    jobs = [
        ("ARS_FYDP_Final_Report", None, "Final Year Design Project II", "BS Computer Science  -  Final Year Design Project II"),
        ("ARS_Thesis", THESIS, "BS Computer Science Thesis", "BS Computer Science Thesis"),
        ("ARS_Project_Report", PROJECT, "Final Year Project Report", "BS Computer Science  -  Project Report"),
    ]
    # Final report uses the default blocks inside build_*.
    from build_final_report import build_docx as docx
    from build_final_report import build_pdf as pdf

    written = []
    docx(OUT / "ARS_FYDP_Final_Report.docx")
    pdf(OUT / "ARS_FYDP_Final_Report.pdf")
    written += [OUT / "ARS_FYDP_Final_Report.docx", OUT / "ARS_FYDP_Final_Report.pdf"]

    docx(OUT / "Assignify.docx", THESIS, "BS Computer Science Thesis", "Assignify")
    pdf(OUT / "Assignify.pdf", THESIS, "BS Computer Science Thesis", "Assignify")
    written += [OUT / "Assignify.docx", OUT / "Assignify.pdf"]

    docx(OUT / "ARS_Project_Report.docx", PROJECT, "Final Year Project Report")
    pdf(OUT / "ARS_Project_Report.pdf", PROJECT, "BS Computer Science  -  Project Report")
    written += [OUT / "ARS_Project_Report.docx", OUT / "ARS_Project_Report.pdf"]

    DOWNLOADS.mkdir(parents=True, exist_ok=True)
    for path in written:
        dest = DOWNLOADS / path.name
        shutil.copy2(path, dest)
        print(dest, dest.stat().st_size)


if __name__ == "__main__":
    main()
