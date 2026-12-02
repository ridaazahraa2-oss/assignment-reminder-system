"""
Generate docs/ARS_Test_Cases.pdf (and sync docs/TEST_CASES.md)
in the same compact layout as BakeryApi — Test Cases.

Run:
  .venv\\Scripts\\python.exe docs\\generate_test_cases_pdf.py
"""

from __future__ import annotations

from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import (
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

DOCS = Path(__file__).resolve().parent
PDF_PATH = DOCS / "ARS_Test_Cases.pdf"
MD_PATH = DOCS / "TEST_CASES.md"

TITLE = "ARS / Assignify — Test Cases"
SCOPE = (
    "Scope: Auth (sheet signup & admin login), Admin users / RBAC, Departments, "
    "Subjects, Classes, Assignments, Quizzes / Gradebook, Reminders, Reports / "
    "Analytics, Profile, Cross-cutting security. Each case lists preconditions, "
    "steps, and expected result. Demo: seed_demo — admin@ars.edu / Admin123!, "
    "teacher@ars.edu / Teacher123!, student@ars.edu / Student123!."
)

# (section_title, [(id, case, steps, expected), ...])
SECTIONS: list[tuple[str, list[tuple[str, str, str, str]]]] = [
    (
        "1. Auth (accounts — Lookup / Register / Login / Forgot / Reset / Me)",
        [
            (
                "1.1",
                "Sheet lookup with valid registration number",
                "GET /api/auth/lookup/?registration_number=<reg> present in student or teacher sheet",
                '200; returns name, email, role, registration_number',
            ),
            (
                "1.2",
                "Sheet lookup with unknown registration number",
                "Lookup a number not in either sheet",
                '404, "Registration number not found in the student or teacher list."',
            ),
            (
                "1.3",
                "Sheet lookup with blank registration number",
                "Call lookup with empty / missing registration_number",
                '400, "Enter a registration number."',
            ),
            (
                "1.4",
                "Register with sheet-backed student",
                "POST /api/auth/register/ with password + student sheet reg",
                "201; JWT access/refresh + user.role = student",
            ),
            (
                "1.5",
                "Register with sheet-backed teacher",
                "Same for a teacher sheet row",
                "201; user.role = teacher",
            ),
            (
                "1.6",
                "Register with duplicate email (case-insensitive)",
                "Register once, then again with same email",
                "Second call 400 with validation error on email",
            ),
            (
                "1.7",
                "Login with correct credentials (student)",
                "POST /api/auth/login/ with student@ars.edu / Student123!",
                "200; JWT + user.role = student",
            ),
            (
                "1.8",
                "Login with correct credentials (teacher)",
                "teacher@ars.edu / Teacher123!",
                "200; JWT + user.role = teacher",
            ),
            (
                "1.9",
                "Login with wrong password",
                "Same email, bad password",
                '401, "Invalid email or password. N attempt(s) remaining."',
            ),
            (
                "1.10",
                "Login with unknown email",
                "Email not in DB",
                '401, "Invalid email or password."',
            ),
            (
                "1.11",
                "Login lockout after 5 failures",
                "Fail login 5 times for an existing user",
                '5th failure 403 with code "LOCKED" (15 minutes)',
            ),
            (
                "1.12",
                "Login while locked",
                "Call login again before lockout expires",
                '403, code "LOCKED", remaining minutes in message',
            ),
            (
                "1.13",
                "Login as inactive user",
                "is_active = false account, correct password",
                "401 / lockout path; no JWT",
            ),
            (
                "1.14",
                "Forgot-password when email not configured",
                "POST /api/auth/forgot-password/ with Resend unset",
                "503 with Resend / EMAIL_HOST_PASSWORD configuration error",
            ),
            (
                "1.15",
                "Forgot-password for registered email",
                "Request reset for a known email (email configured)",
                '200, "If that email is registered, a reset link has been sent."',
            ),
            (
                "1.16",
                "Forgot-password for unregistered email",
                "Request reset for unknown email (email configured)",
                "200, same generic message (no user enumeration)",
            ),
            (
                "1.17",
                "Reset with valid uid + token",
                "POST /api/auth/reset-password/ with valid uid, token, new password",
                '200, "Password has been reset. You can log in now."; lockout cleared',
            ),
            (
                "1.18",
                "Reset with invalid / expired token",
                "Same with bad or reused token",
                '400, "Reset link is invalid or has expired."',
            ),
            (
                "1.19",
                "Reset with invalid uid",
                "Malformed / unknown uid",
                '400, "Invalid reset link."',
            ),
            (
                "1.20",
                "/me without token",
                "GET /api/auth/me unauthenticated",
                "401",
            ),
            (
                "1.21",
                "/me with valid token",
                "Authenticated GET /api/auth/me",
                "200; profile including role and perm_* flags",
            ),
            (
                "1.22",
                "Admin login page — admin succeeds",
                "UI /admin-login with admin@ars.edu / Admin123!",
                "Redirect to /admin-panel",
            ),
            (
                "1.23",
                "Admin login page — student rejected",
                "UI /admin-login with student credentials",
                'Session cleared; "This page is for administrators only."',
            ),
            (
                "1.24",
                "Admin login page — teacher rejected",
                "Same with teacher credentials",
                "Same admin-only error; not left on admin routes",
            ),
            (
                "1.25",
                "Student / teacher login page",
                "UI /login with student or teacher",
                "Lands on /student or /teacher home",
            ),
        ],
    ),
    (
        "2. Admin users & RBAC (/api/auth/users/)",
        [
            (
                "2.1",
                "List users as admin",
                "GET /api/auth/users/ as admin",
                "200; users with role and perm_* flags",
            ),
            (
                "2.2",
                "Search users",
                "GET /api/auth/users/?q=<name or email>",
                "200; filtered subset",
            ),
            (
                "2.3",
                "Filter by role",
                "GET /api/auth/users/?role=student",
                "Only students returned",
            ),
            (
                "2.4",
                "Create user as admin",
                "POST /api/auth/users/ with name, email, password, role",
                "201; user created",
            ),
            (
                "2.5",
                "Create with invalid role",
                "POST with role outside student/teacher/admin",
                "400 validation error",
            ),
            (
                "2.6",
                "Patch role / permissions",
                "PATCH /api/auth/users/<id>/ set perm_manage_users, perm_manage_all_classes, perm_view_reports",
                "200; flags updated",
            ),
            (
                "2.7",
                "Deactivate user",
                "PATCH is_active: false",
                "200; inactive user cannot obtain JWT",
            ),
            (
                "2.8",
                "Protect last active admin",
                "Demote or deactivate the only active admin",
                "400; last admin cannot be removed / demoted",
            ),
            (
                "2.9",
                "Non-admin list users",
                "Student/teacher without perm_manage_users calls GET users",
                '403, "Forbidden."',
            ),
            (
                "2.10",
                "Teacher with perm_manage_users",
                "Grant flag to teacher; call GET/POST users",
                "Succeeds like admin for user management",
            ),
            (
                "2.11",
                "Admin UI Users panel",
                "Open /admin-panel as admin; create and search",
                "UI lists users; create form adds row after refresh",
            ),
        ],
    ),
    (
        "3. Departments (/api/departments/)",
        [
            (
                "3.1",
                "Create department (auto code)",
                'Admin POST /api/departments/ with { "name": "…" } only',
                "201; code is numeric (auto next); class_count present",
            ),
            (
                "3.2",
                "List departments as admin",
                "GET /api/departments/",
                "200; includes inactive if admin/manager",
            ),
            (
                "3.3",
                "List departments as student/teacher",
                "Same GET without manage-users right",
                "200; only is_active=true",
            ),
            (
                "3.4",
                "Search departments",
                "GET /api/departments/?q=<name or code>",
                "Filtered by name/code icontains",
            ),
            (
                "3.5",
                "Department detail",
                "GET /api/departments/<id>/",
                "200; fields + nested classes scoped to viewer",
            ),
            (
                "3.6",
                "Patch department",
                "Admin PATCH name / description / is_active",
                "200; code remains numeric",
            ),
            (
                "3.7",
                "Create with empty name",
                "POST missing/blank name",
                "400 validation error",
            ),
            (
                "3.8",
                "Non-manager create",
                "Student POST department",
                '403, "Forbidden."',
            ),
            (
                "3.9",
                "Delete department with subjects",
                "DELETE when subjects still exist",
                '400, "Cannot delete a department that still has subjects."',
            ),
            (
                "3.10",
                "Delete department with classes",
                "DELETE when classes still linked",
                '400, "Cannot delete a department that still has classes."',
            ),
            (
                "3.11",
                "Delete empty department",
                "DELETE with no subjects/classes",
                "204",
            ),
            (
                "3.12",
                "Inactive department detail as student",
                "GET inactive dept without manage-users",
                '404, "Department not found."',
            ),
            (
                "3.13",
                "Admin UI Departments",
                "/admin/departments create + open detail",
                "Profile shows code, name, linked classes",
            ),
        ],
    ),
    (
        "4. Subjects (/api/subjects/)",
        [
            (
                "4.1",
                "Create subject under department",
                "Admin POST /api/subjects/ with name + department_id",
                "201; auto numeric code; nested department info",
            ),
            (
                "4.2",
                "List subjects",
                "GET /api/subjects/",
                "200; active-only for non-managers",
            ),
            (
                "4.3",
                "Filter by department",
                "GET /api/subjects/?department=<id>",
                "Only subjects of that department",
            ),
            (
                "4.4",
                "Subject detail",
                "GET /api/subjects/<id>/",
                "200; subject + scoped classes list",
            ),
            (
                "4.5",
                "Patch subject",
                "Admin PATCH name / active / department",
                "200",
            ),
            (
                "4.6",
                "Create without department",
                "POST missing department_id",
                "400 validation error",
            ),
            (
                "4.7",
                "Non-manager create",
                "Teacher without manage-users POSTs",
                '403, "Forbidden."',
            ),
            (
                "4.8",
                "Inactive subject hidden from student",
                "GET detail of inactive subject as student",
                "404",
            ),
            (
                "4.9",
                "Admin UI Subjects",
                "/admin/subjects create under chosen department",
                "Detail shows numeric code and department",
            ),
        ],
    ),
    (
        "5. Classes (/api/classes/)",
        [
            (
                "5.1",
                "Teacher creates class with subject",
                "POST /api/classes/ as teacher with { name, subject_id } (no category)",
                "201; join_code auto; department from subject; teacher = caller",
            ),
            (
                "5.2",
                "Create class UI has no Category",
                "Open create-class form on /classes",
                "No Category field; subject required",
            ),
            (
                "5.3",
                "Student cannot create class",
                "Student POST /api/classes/",
                '403, "Only teachers can create classes."',
            ),
            (
                "5.4",
                "Student joins with valid code",
                "POST /api/classes/join/ with join_code",
                "201 if first join (created: true); assignments fan out",
            ),
            (
                "5.5",
                "Re-join same class",
                "Same student joins again with same code",
                "200, created: false",
            ),
            (
                "5.6",
                "Invalid join code",
                "Wrong / archived class code",
                '404, "Invalid join code."',
            ),
            (
                "5.7",
                "Teacher join rejected",
                "Teacher calls join endpoint",
                "403 (students only)",
            ),
            (
                "5.8",
                "Leave class",
                "Student POST /api/classes/<id>/leave/",
                "Enrollment removed",
            ),
            (
                "5.9",
                "Enroll by email (teacher)",
                "Teacher POST /api/classes/<id>/enroll/ with student email",
                "Student enrolled; existing assignments fan out",
            ),
            (
                "5.10",
                "Class detail unauthorized",
                "Non-member / non-owner without manage-all-classes",
                "403 / 404 per access helpers",
            ),
            (
                "5.11",
                "List visible classes",
                "GET /api/classes/ as each role",
                "Student: enrolled; teacher: own (or all with flag)",
            ),
            (
                "5.12",
                "Add course section",
                "Teacher creates section on class",
                "201; section appears in class detail",
            ),
        ],
    ),
    (
        "6. Assignments (/api/assignments/)",
        [
            (
                "6.1",
                "Teacher creates assignment",
                "POST /api/assignments/teacher/ with classroom, title, deadline, suggested hours, files",
                "201; StudentAssignment row per enrolled student",
            ),
            (
                "6.2",
                "Student cannot create assignment",
                "Student POST teacher create endpoint",
                '403, "Only teachers can create assignments."',
            ),
            (
                "6.3",
                "Create fans out rows",
                "Create while N students enrolled",
                "Exactly N StudentAssignment rows",
            ),
            (
                "6.4",
                "Attachments cap",
                "Upload more than 5 files on one assignment",
                '400, "Maximum 5 attachments per assignment."',
            ),
            (
                "6.5",
                "Student list / hub",
                "GET /api/assignments/student/ (order by deadline)",
                "200; student rows only; /assignments shows deadlines",
            ),
            (
                "6.6",
                "Set priority",
                "Student PATCH priority high/medium/low",
                "200; priority saved",
            ),
            (
                "6.7",
                "Time estimate — teacher hours win",
                "Assignment has suggested_hours; open student detail",
                "Estimated hours = teacher suggestion (≥ 1h heuristic otherwise)",
            ),
            (
                "6.8",
                "Submit before deadline",
                "POST /api/assignments/student/<id>/submit/ with ≥1 file before deadline",
                "Status submitted; is_late = false",
            ),
            (
                "6.9",
                "Submit with no files",
                "Submit with empty file list",
                '400, "Upload at least one file."',
            ),
            (
                "6.10",
                "Submit after deadline (no late)",
                "Submit when now > deadline (even if allow_late=true in DB)",
                '400, "Late submissions are not allowed."',
            ),
            (
                "6.11",
                "Teacher progress view",
                "GET /api/assignments/teacher/<id>/",
                "200; per-student rows + latest submission",
            ),
            (
                "6.12",
                "Assignment form UI — no score / late toggles",
                "Open /assignments/new",
                "No max-score or allow-late controls",
            ),
            (
                "6.13",
                "Overdue marking",
                "Past-deadline unmarked work; run overdue / reminder job",
                "Status becomes overdue",
            ),
            (
                "6.14",
                "Teacher cannot submit as student",
                "Teacher calls student submit endpoint",
                '403, "Students only."',
            ),
            (
                "6.15",
                "Delete attachment (teacher)",
                "Teacher deletes assignment attachment",
                "204; file removed",
            ),
            (
                "6.16",
                "Edit assignment deadline",
                "Teacher PATCH title/deadline",
                "200; students see updated countdown",
            ),
        ],
    ),
    (
        "7. Quizzes & gradebook (/api/quizzes/, /api/gradebook/)",
        [
            (
                "7.1",
                "Teacher creates quiz",
                "POST /api/quizzes/ with MCQ/TF/short/essay, timer, max score, classroom",
                "201; quiz on class Quizzes tab",
            ),
            (
                "7.2",
                "Student starts quiz",
                "POST /api/quizzes/<id>/start/",
                "200; attempt created / timer begins",
            ),
            (
                "7.3",
                "Student submits quiz",
                "POST /api/quizzes/<id>/submit/ with answers",
                "200; auto-score for objective items",
            ),
            (
                "7.4",
                "Teacher views results",
                "GET /api/quizzes/<id>/results/",
                "200; attempts and scores visible",
            ),
            (
                "7.5",
                "Grade subjective attempt",
                "POST /api/quizzes/attempts/<id>/grade/",
                "200; manual score within max",
            ),
            (
                "7.6",
                "Non-class member cannot take quiz",
                "Unenrolled student starts quiz",
                "403 / 404 per quiz access rules",
            ),
            (
                "7.7",
                "Gradebook JSON",
                "GET /api/gradebook/?classroom=<id>",
                "200; weighted final from assignment_weight / quiz_weight",
            ),
            (
                "7.8",
                "Gradebook CSV export",
                "Teacher GET /api/gradebook/?classroom=<id>&format=csv",
                "CSV download gradebook-<id>.csv",
            ),
            (
                "7.9",
                "Gradebook PDF export",
                "Teacher GET /api/gradebook/?classroom=<id>&format=pdf",
                "PDF attachment download",
            ),
            (
                "7.10",
                "Student views own gradebook row",
                "Student opens class Grades tab",
                "Sees own progress; export restricted to managers",
            ),
        ],
    ),
    (
        "8. Reminders (/api/notifications/)",
        [
            (
                "8.1",
                "Severity within 24h",
                "Incomplete work due in ≤24h; run reminders",
                "Notification severity high",
            ),
            (
                "8.2",
                "Severity within 3 days",
                "Due in >24h and ≤72h, medium priority",
                "Severity medium",
            ),
            (
                "8.3",
                "Severity within 7 days",
                "Due in >72h and ≤168h, medium priority",
                "Severity low",
            ),
            (
                "8.4",
                "High priority escalates",
                "Due in 5 days with priority high",
                "Severity escalated (low→medium or medium→high)",
            ),
            (
                "8.5",
                "Outside 7-day window",
                "Due in >7 days",
                "No reminder generated for that row",
            ),
            (
                "8.6",
                "Overdue severity",
                "Past deadline, not submitted/completed",
                "Severity overdue (after mark_overdue)",
            ),
            (
                "8.7",
                "List notifications",
                "GET /api/notifications/",
                "200; results + unread count",
            ),
            (
                "8.8",
                "Mark one read",
                "POST /api/notifications/<id>/read/",
                "Marked read; unread count decreases",
            ),
            (
                "8.9",
                "Mark all read",
                "POST /api/notifications/read-all/",
                "All caller’s notifications read",
            ),
            (
                "8.10",
                "Run reminder job",
                "POST /api/notifications/run/ (authenticated)",
                "200; created count of new reminders",
            ),
            (
                "8.11",
                "Dedup on second run",
                "Run reminders twice without state change",
                "Second run creates 0 extra rows",
            ),
            (
                "8.12",
                "UI Reminders page",
                "/reminders as student after run with due work",
                "Colour-coded list; mark read / mark all works",
            ),
        ],
    ),
    (
        "9. Reports / Analytics (/api/analytics/)",
        [
            (
                "9.1",
                "Student weekly stats",
                "GET /api/analytics/?period=weekly as student",
                "200; due / completed / overdue counters",
            ),
            (
                "9.2",
                "Monthly period",
                "?period=monthly",
                "Stats for ~30-day window",
            ),
            (
                "9.3",
                "Teacher / class breakdown",
                "Teacher opens /reports",
                "Charts by class / workload visible",
            ),
            (
                "9.4",
                "PDF download",
                "GET /api/analytics/pdf/",
                "PDF file downloads",
            ),
            (
                "9.5",
                "Unauthenticated analytics",
                "No JWT",
                "401",
            ),
            (
                "9.6",
                "Student gets own stats only",
                "Student GET /api/analytics/",
                "200 with student-scoped counters (not teacher workload)",
            ),
            (
                "9.7",
                "Teacher / admin reports UI",
                "Open /reports as teacher or admin",
                "Charts + PDF available (can_view_reports)",
            ),
        ],
    ),
    (
        "10. Profile (/api/auth/me, /api/auth/change-password/)",
        [
            (
                "10.1",
                "Update name",
                "PATCH /api/auth/me with new name",
                "200; name updated",
            ),
            (
                "10.2",
                "Toggle email reminders",
                "PATCH email_notifications true/false",
                "200; preference saved",
            ),
            (
                "10.3",
                "Email read-only in UI",
                "Open /profile",
                "Email field not editable",
            ),
            (
                "10.4",
                "Change password — correct current",
                "POST /api/auth/change-password/ with current + new",
                '200, "Password updated."',
            ),
            (
                "10.5",
                "Change password — wrong current",
                "Bad current password",
                '400, "Current password is incorrect."',
            ),
            (
                "10.6",
                "Login with new password",
                "After change, login with new password",
                "200 JWT",
            ),
        ],
    ),
    (
        "11. Cross-cutting / security",
        [
            (
                "11.1",
                "Unauthenticated access to protected API",
                "Call /api/classes/, /api/assignments/student/, etc. without JWT",
                "401",
            ),
            (
                "11.2",
                "Wrong role on teacher-only endpoint",
                "Student hits teacher assignment create",
                "403",
            ),
            (
                "11.3",
                "Wrong role on student-only endpoint",
                "Teacher hits student submit",
                "403",
            ),
            (
                "11.4",
                "Expired JWT",
                "Wait past access-token lifetime; call protected endpoint",
                "401",
            ),
            (
                "11.5",
                "Safe search input",
                "Department/user search with %, ', special characters",
                "No 500; parameterized ORM; empty or safe matches",
            ),
            (
                "11.6",
                "Admin Django path vs SPA",
                "Browse /admin-login and /admin-panel via Vite",
                "SPA routes work (proxy excludes them from Django /admin/)",
            ),
            (
                "11.7",
                "Messages module not in UI",
                "Inspect main nav after login",
                "No Messages page in sidebar",
            ),
        ],
    ),
]

NOTES = [
    "Cases 1.11–1.12 need five deliberate failed logins; lockout is ~15 minutes (LOGIN_LOCKOUT_MINUTES).",
    "Cases 1.1–1.5 need Google Sheet rows for student/teacher registration numbers; without sheet access, assert 502/404 from lookup instead.",
    "Cases 1.14–1.18 depend on Resend / email settings; when unset, prefer asserting 503 rather than the full reset email flow.",
    "Cases 6.10 and 8.11 are high value for the FYP demo: late submit must always 400; second reminder run must not duplicate.",
    "Cases 8.1–8.4 can be verified via compute_severity or by setting deadlines relative to now then POST /api/notifications/run/.",
    'Prefer asserting 403 for wrong-role mutations and 404 for invalid join codes / missing resources where the API already does so — do not "fix" a 403 into a 404 during refactors without updating this document.',
    "Automated coverage: python manage.py test (see also TEST_PLAN.md). This document is the full manual / viva test-case set.",
]


def _escape(text: str) -> str:
    return (
        text.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
    )


def build_pdf() -> None:
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "DocTitle",
        parent=styles["Heading1"],
        fontName="Helvetica-Bold",
        fontSize=16,
        leading=20,
        spaceAfter=8,
        textColor=colors.HexColor("#111827"),
    )
    scope_style = ParagraphStyle(
        "Scope",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=9,
        leading=12,
        spaceAfter=14,
        textColor=colors.HexColor("#374151"),
    )
    section_style = ParagraphStyle(
        "SectionHead",
        parent=styles["Heading2"],
        fontName="Helvetica-Bold",
        fontSize=11,
        leading=14,
        spaceBefore=10,
        spaceAfter=6,
        textColor=colors.HexColor("#111827"),
    )
    cell_style = ParagraphStyle(
        "Cell",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=8,
        leading=10,
        alignment=TA_LEFT,
    )
    header_style = ParagraphStyle(
        "HeaderCell",
        parent=cell_style,
        fontName="Helvetica-Bold",
        textColor=colors.white,
    )
    notes_title = ParagraphStyle(
        "NotesTitle",
        parent=styles["Heading2"],
        fontName="Helvetica-Bold",
        fontSize=11,
        spaceBefore=14,
        spaceAfter=6,
    )
    notes_body = ParagraphStyle(
        "NotesBody",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=9,
        leading=12,
        spaceAfter=4,
    )

    col_widths = [0.45 * inch, 1.55 * inch, 2.55 * inch, 2.55 * inch]

    def cell(text: str, style=cell_style) -> Paragraph:
        return Paragraph(_escape(text).replace("\n", "<br/>"), style)

    def make_table(rows: list[tuple[str, str, str, str]]) -> Table:
        data = [
            [
                cell("#", header_style),
                cell("Case", header_style),
                cell("Steps", header_style),
                cell("Expected", header_style),
            ]
        ]
        for num, case, steps, expected in rows:
            data.append(
                [cell(num), cell(case), cell(steps), cell(expected)]
            )
        table = Table(data, colWidths=col_widths, repeatRows=1)
        table.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1b365d")),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                    ("FONTSIZE", (0, 0), (-1, -1), 8),
                    ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#cbd5e1")),
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                    ("LEFTPADDING", (0, 0), (-1, -1), 4),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 4),
                    ("TOPPADDING", (0, 0), (-1, -1), 3),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
                    (
                        "ROWBACKGROUNDS",
                        (0, 1),
                        (-1, -1),
                        [colors.white, colors.HexColor("#f8fafc")],
                    ),
                ]
            )
        )
        return table

    doc = SimpleDocTemplate(
        str(PDF_PATH),
        pagesize=A4,
        leftMargin=0.6 * inch,
        rightMargin=0.6 * inch,
        topMargin=0.55 * inch,
        bottomMargin=0.55 * inch,
        title=TITLE,
        author="Aqsa Malik, Kashaf Ishfaq, Rida Zahra",
    )

    story: list = [
        Paragraph(_escape(TITLE), title_style),
        Paragraph(_escape(SCOPE), scope_style),
    ]

    for heading, rows in SECTIONS:
        story.append(Paragraph(_escape(heading), section_style))
        story.append(make_table(rows))
        story.append(Spacer(1, 4))

    story.append(Paragraph("Notes for a tester:", notes_title))
    for note in NOTES:
        story.append(Paragraph("• " + _escape(note), notes_body))

    doc.build(story)
    print(f"Wrote {PDF_PATH}")


def build_markdown() -> None:
    lines = [
        f"# {TITLE}",
        "",
        "**Team:** Aqsa Malik, Kashaf Ishfaq, Rida Zahra — University of Southern Punjab",
        "",
        SCOPE,
        "",
        "Printable PDF: [`ARS_Test_Cases.pdf`](ARS_Test_Cases.pdf) (same layout as the BakeryApi reference).",
        "",
    ]
    for heading, rows in SECTIONS:
        lines.append(f"## {heading}")
        lines.append("")
        lines.append("| # | Case | Steps | Expected |")
        lines.append("|---|---|---|---|")
        for num, case, steps, expected in rows:
            def esc(s: str) -> str:
                return s.replace("|", "\\|")

            lines.append(
                f"| {esc(num)} | {esc(case)} | {esc(steps)} | {esc(expected)} |"
            )
        lines.append("")
    lines.append("## Notes for a tester")
    lines.append("")
    for note in NOTES:
        lines.append(f"- {note}")
    lines.append("")
    MD_PATH.write_text("\n".join(lines), encoding="utf-8")
    print(f"Wrote {MD_PATH}")


if __name__ == "__main__":
    build_pdf()
    build_markdown()
