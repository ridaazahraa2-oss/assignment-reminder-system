from datetime import timedelta
from unittest.mock import patch

from django.test import TestCase, override_settings
from django.utils import timezone
from rest_framework.test import APIClient

from accounts.models import User
from accounts.sheet_lookup import normalize_reg
from assignments.models import Assignment, StudentAssignment
from assignments.services import estimate_hours, mark_overdue
from classrooms.models import Classroom, Department, Enrollment, Subject
from notifications.models import Notification
from notifications.services import compute_severity, generate_reminders


def fake_lookup(registration_number):
    key = normalize_reg(registration_number)
    directory = {
        "BSE123": {
            "registration_number": "BSE123",
            "name": "Ayesha",
            "email": "a@test.com",
            "role": "student",
        },
        "EMP001": {
            "registration_number": "EMP001",
            "name": "Dr Khan",
            "email": "treg@test.com",
            "role": "teacher",
        },
    }
    return directory.get(key), None


class SheetLookupParseTests(TestCase):
    def test_parses_student_and_teacher_headers(self):
        from accounts.sheet_lookup import _row_record

        student = _row_record(
            {
                "Registration No": "BSE-01",
                "Name": "Ali",
                "Email": "ali@usp.edu.pk",
            },
            "student",
        )
        self.assertEqual(student["registration_number"], "BSE-01")
        self.assertEqual(student["role"], "student")
        teacher = _row_record(
            {
                "Employee ID": "T-9",
                "Full Name": "Sara",
                "Email Address": "sara@usp.edu.pk",
            },
            "teacher",
        )
        self.assertEqual(teacher["registration_number"], "T-9")
        self.assertEqual(teacher["email"], "sara@usp.edu.pk")
        self.assertEqual(teacher["role"], "teacher")


class AuthTests(TestCase):
    def setUp(self):
        self.client = APIClient()

    @patch("accounts.sheet_lookup.lookup_registration", side_effect=fake_lookup)
    def test_register_and_login(self, _mock):
        lookup = self.client.get("/api/auth/lookup/", {"registration_number": "bse123"})
        self.assertEqual(lookup.status_code, 200)
        self.assertEqual(lookup.data["email"], "a@test.com")
        self.assertEqual(lookup.data["role"], "student")

        res = self.client.post(
            "/api/auth/register/",
            {
                "registration_number": "BSE123",
                "password": "SecurePass123!",
            },
            format="json",
        )
        self.assertEqual(res.status_code, 201)
        self.assertIn("access", res.data)
        self.assertEqual(res.data["user"]["role"], "student")
        self.assertEqual(res.data["user"]["registration_number"], "BSE123")

        res = self.client.post(
            "/api/auth/login/",
            {"email": "a@test.com", "password": "SecurePass123!"},
            format="json",
        )
        self.assertEqual(res.status_code, 200)
        self.assertIn("access", res.data)

    @patch("accounts.sheet_lookup.lookup_registration", side_effect=fake_lookup)
    def test_register_teacher_from_sheet(self, _mock):
        res = self.client.post(
            "/api/auth/register/",
            {"registration_number": "EMP001", "password": "SecurePass123!"},
            format="json",
        )
        self.assertEqual(res.status_code, 201)
        self.assertEqual(res.data["user"]["role"], "teacher")
        self.assertEqual(res.data["user"]["email"], "treg@test.com")

    @patch("accounts.sheet_lookup.lookup_registration", side_effect=fake_lookup)
    def test_unknown_registration_number(self, _mock):
        lookup = self.client.get("/api/auth/lookup/", {"registration_number": "NOPE"})
        self.assertEqual(lookup.status_code, 404)
        res = self.client.post(
            "/api/auth/register/",
            {"registration_number": "NOPE", "password": "SecurePass123!"},
            format="json",
        )
        self.assertEqual(res.status_code, 400)

    @patch("accounts.sheet_lookup.lookup_registration", side_effect=fake_lookup)
    def test_duplicate_registration(self, _mock):
        first = self.client.post(
            "/api/auth/register/",
            {"registration_number": "BSE123", "password": "SecurePass123!"},
            format="json",
        )
        self.assertEqual(first.status_code, 201)
        second = self.client.post(
            "/api/auth/register/",
            {"registration_number": "BSE123", "password": "SecurePass123!"},
            format="json",
        )
        self.assertEqual(second.status_code, 400)

    def test_lockout_after_five_failures(self):
        User.objects.create_user(
            email="lock@test.com",
            name="Lock",
            password="SecurePass123!",
            role="student",
        )
        for i in range(4):
            res = self.client.post(
                "/api/auth/login/",
                {"email": "lock@test.com", "password": "wrong"},
                format="json",
            )
            self.assertEqual(res.status_code, 401)
        res = self.client.post(
            "/api/auth/login/",
            {"email": "lock@test.com", "password": "wrong"},
            format="json",
        )
        self.assertEqual(res.status_code, 403)
        self.assertEqual(res.data["code"], "LOCKED")

    def test_student_cannot_create_assignment(self):
        student = User.objects.create_user(
            email="s@test.com",
            name="Stu",
            password="SecurePass123!",
            role="student",
        )
        self.client.force_authenticate(student)
        res = self.client.post(
            "/api/assignments/teacher/",
            {
                "title": "Nope",
                "description": "x",
                "deadline": timezone.now().isoformat(),
            },
            format="json",
        )
        self.assertEqual(res.status_code, 403)


class ClassroomTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.teacher = User.objects.create_user(
            email="t@test.com",
            name="Teacher",
            password="SecurePass123!",
            role="teacher",
        )
        self.student = User.objects.create_user(
            email="s@test.com",
            name="Student",
            password="SecurePass123!",
            role="student",
        )

    def test_join_code_enrolls_student(self):
        dept, _ = Department.objects.get_or_create(
            name="Computer Science",
            defaults={"code": "1"},
        )
        subject = Subject.objects.create(
            name="Software Engineering", department=dept
        )
        self.client.force_authenticate(self.teacher)
        res = self.client.post(
            "/api/classes/",
            {
                "name": "SE",
                "subject_id": subject.id,
            },
            format="json",
        )
        self.assertEqual(res.status_code, 201)
        code = res.data["join_code"]

        self.client.force_authenticate(self.student)
        res = self.client.post("/api/classes/join/", {"join_code": code}, format="json")
        self.assertEqual(res.status_code, 201)
        self.assertTrue(
            Enrollment.objects.filter(
                student=self.student, classroom__join_code=code
            ).exists()
        )


class AssignmentReminderTests(TestCase):
    def setUp(self):
        self.teacher = User.objects.create_user(
            email="t@test.com",
            name="Teacher",
            password="SecurePass123!",
            role="teacher",
        )
        self.student = User.objects.create_user(
            email="s@test.com",
            name="Student",
            password="SecurePass123!",
            role="student",
        )
        self.classroom = Classroom.objects.create(
            name="SE",
            subject=Subject.objects.create(
                name="SE",
                department=Department.objects.create(name="CS Dept", code="101"),
            ),
            teacher=self.teacher,
        )
        Enrollment.objects.create(student=self.student, classroom=self.classroom)
        self.client = APIClient()

    def test_create_fans_out_and_estimates_time(self):
        self.client.force_authenticate(self.teacher)
        deadline = timezone.now() + timedelta(days=5)
        res = self.client.post(
            "/api/assignments/teacher/",
            {
                "classroom": self.classroom.id,
                "title": "Lab 1",
                "description": " ".join(["task"] * 80),
                "deadline": deadline.isoformat(),
            },
            format="json",
        )
        self.assertEqual(res.status_code, 201)
        row = StudentAssignment.objects.get(
            student=self.student, assignment_id=res.data["id"]
        )
        self.assertGreaterEqual(row.estimated_hours, 1)
        self.assertEqual(row.status, StudentAssignment.Status.ASSIGNED)

    def test_overdue_marking(self):
        assignment = Assignment.objects.create(
            classroom=self.classroom,
            title="Late",
            description="late work",
            deadline=timezone.now() - timedelta(hours=1),
            created_by=self.teacher,
        )
        row = StudentAssignment.objects.create(
            assignment=assignment,
            student=self.student,
            estimated_hours=2,
        )
        updated = mark_overdue()
        self.assertEqual(updated, 1)
        row.refresh_from_db()
        self.assertEqual(row.status, StudentAssignment.Status.OVERDUE)

    def test_severity_windows(self):
        now = timezone.now()
        self.assertEqual(
            compute_severity(now + timedelta(hours=10), "medium", now),
            "high",
        )
        self.assertEqual(
            compute_severity(now + timedelta(days=2), "medium", now),
            "medium",
        )
        self.assertEqual(
            compute_severity(now + timedelta(days=5), "medium", now),
            "low",
        )
        self.assertEqual(
            compute_severity(now + timedelta(days=5), "high", now),
            "medium",
        )

    @override_settings(EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend")
    def test_reminder_generation_dedupes(self):
        assignment = Assignment.objects.create(
            classroom=self.classroom,
            title="Soon",
            description="soon",
            deadline=timezone.now() + timedelta(hours=10),
            created_by=self.teacher,
        )
        StudentAssignment.objects.create(
            assignment=assignment,
            student=self.student,
            estimated_hours=2,
            priority=StudentAssignment.Priority.HIGH,
        )
        first = generate_reminders()
        second = generate_reminders()
        self.assertEqual(first, 1)
        self.assertEqual(second, 0)
        self.assertTrue(
            Notification.objects.filter(
                user=self.student, severity="high", channel="in_app"
            ).exists()
        )

    def test_estimate_uses_teacher_hours(self):
        assignment = Assignment(
            description="short",
            deadline=timezone.now() + timedelta(days=3),
            teacher_suggested_hours=6,
        )
        self.assertEqual(estimate_hours(assignment), 6.0)


class MoodleModuleTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.teacher = User.objects.create_user(
            email="t@test.com", name="Teacher", password="SecurePass123!", role="teacher"
        )
        self.student = User.objects.create_user(
            email="s@test.com", name="Student", password="SecurePass123!", role="student"
        )
        self.classroom = Classroom.objects.create(
            name="SE",
            subject=Subject.objects.create(
                name="SE",
                department=Department.objects.create(name="CS Moodle", code="201"),
            ),
            teacher=self.teacher,
            assignment_weight=60,
            quiz_weight=40,
        )
        Enrollment.objects.create(student=self.student, classroom=self.classroom)

    def test_cannot_self_register_as_admin(self):
        res = self.client.post(
            "/api/auth/register/",
            {"email": "x@test.com", "name": "X", "password": "SecurePass123!", "role": "admin"},
            format="json",
        )
        self.assertEqual(res.status_code, 400)

    def test_student_cannot_list_users(self):
        self.client.force_authenticate(self.student)
        res = self.client.get("/api/auth/users/")
        self.assertEqual(res.status_code, 403)

    def test_admin_can_list_users_and_grant_rights(self):
        admin = User.objects.create_user(
            email="admin@test.com",
            name="Admin",
            password="SecurePass123!",
            role="admin",
        )
        self.client.force_authenticate(admin)
        res = self.client.get("/api/auth/users/")
        self.assertEqual(res.status_code, 200)
        emails = {row["email"] for row in res.data}
        self.assertIn(self.student.email, emails)
        self.assertIn(self.teacher.email, emails)

        patch = self.client.patch(
            f"/api/auth/users/{self.teacher.id}/",
            {
                "perm_manage_users": True,
                "perm_manage_all_classes": True,
                "perm_view_reports": True,
            },
            format="json",
        )
        self.assertEqual(patch.status_code, 200)
        self.teacher.refresh_from_db()
        self.assertTrue(self.teacher.perm_manage_users)
        self.assertTrue(self.teacher.can_manage_users())
        self.assertTrue(self.teacher.can_manage_all_classes())
        self.assertTrue(self.teacher.can_view_reports())

        self.client.force_authenticate(self.teacher)
        listed = self.client.get("/api/auth/users/")
        self.assertEqual(listed.status_code, 200)

    def test_cannot_demote_last_admin(self):
        admin = User.objects.create_user(
            email="onlyadmin@test.com",
            name="Only Admin",
            password="SecurePass123!",
            role="admin",
        )
        self.client.force_authenticate(admin)
        res = self.client.patch(
            f"/api/auth/users/{admin.id}/",
            {"role": "teacher"},
            format="json",
        )
        self.assertEqual(res.status_code, 400)
        admin.refresh_from_db()
        self.assertEqual(admin.role, User.Role.ADMIN)

    def test_department_crud_and_class_link(self):
        admin = User.objects.create_user(
            email="deptadmin@test.com",
            name="Dept Admin",
            password="SecurePass123!",
            role="admin",
        )
        self.client.force_authenticate(self.student)
        denied = self.client.post(
            "/api/departments/",
            {"name": "Math", "description": "Mathematics"},
            format="json",
        )
        self.assertEqual(denied.status_code, 403)

        self.client.force_authenticate(admin)
        created = self.client.post(
            "/api/departments/",
            {"name": "Math", "description": "Mathematics"},
            format="json",
        )
        self.assertEqual(created.status_code, 201)
        self.assertTrue(created.data["code"])
        self.assertTrue(str(created.data["code"]).isdigit())
        dept_id = created.data["id"]

        self.client.force_authenticate(self.student)
        subject_denied = self.client.post(
            "/api/subjects/",
            {"name": "Calculus", "department_id": dept_id},
            format="json",
        )
        self.assertEqual(subject_denied.status_code, 403)

        self.client.force_authenticate(admin)
        subject_res = self.client.post(
            "/api/subjects/",
            {"name": "Calculus", "department_id": dept_id, "description": "Calc"},
            format="json",
        )
        self.assertEqual(subject_res.status_code, 201)
        self.assertTrue(str(subject_res.data["code"]).isdigit())
        subject_id = subject_res.data["id"]

        self.client.force_authenticate(self.teacher)
        room = self.client.post(
            "/api/classes/",
            {
                "name": "Calc I",
                "subject_id": subject_id,
                "category": "general",
            },
            format="json",
        )
        self.assertEqual(room.status_code, 201)
        self.assertEqual(room.data["subject"]["id"], subject_id)
        self.assertEqual(room.data["department"]["id"], dept_id)

        detail = self.client.get(f"/api/subjects/{subject_id}/")
        self.assertEqual(detail.status_code, 200)
        class_ids = {c["id"] for c in detail.data["classes"]}
        self.assertIn(room.data["id"], class_ids)

        self.client.force_authenticate(admin)
        blocked = self.client.delete(f"/api/subjects/{subject_id}/")
        self.assertEqual(blocked.status_code, 400)

        dept_detail = self.client.get(f"/api/departments/{dept_id}/")
        self.assertEqual(dept_detail.status_code, 200)

    def test_submit_and_reject_late(self):
        assignment = Assignment.objects.create(
            classroom=self.classroom,
            title="Lab",
            description="do it",
            deadline=timezone.now() + timedelta(days=1),
            created_by=self.teacher,
        )
        row = StudentAssignment.objects.create(
            assignment=assignment, student=self.student, estimated_hours=2
        )
        self.client.force_authenticate(self.student)
        from django.core.files.uploadedfile import SimpleUploadedFile

        f = SimpleUploadedFile("a.pdf", b"%PDF-1.4 hello", content_type="application/pdf")
        res = self.client.post(
            f"/api/assignments/student/{row.id}/submit/",
            {"files": f},
            format="multipart",
        )
        self.assertEqual(res.status_code, 201)
        self.assertEqual(res.data["status"], "submitted")

        bad = SimpleUploadedFile("notes.txt", b"not pdf", content_type="text/plain")
        bad_res = self.client.post(
            f"/api/assignments/student/{row.id}/submit/",
            {"files": bad},
            format="multipart",
        )
        self.assertEqual(bad_res.status_code, 400)
        self.assertIn("PDF", bad_res.data["error"])

        late = Assignment.objects.create(
            classroom=self.classroom,
            title="Late lab",
            description="too late",
            deadline=timezone.now() - timedelta(hours=1),
            created_by=self.teacher,
            allow_late=True,
        )
        late_row = StudentAssignment.objects.create(
            assignment=late, student=self.student, estimated_hours=2
        )
        late_file = SimpleUploadedFile(
            "b.pdf", b"%PDF-1.4 late", content_type="application/pdf"
        )
        res = self.client.post(
            f"/api/assignments/student/{late_row.id}/submit/",
            {"files": late_file},
            format="multipart",
        )
        self.assertEqual(res.status_code, 400)
        self.assertIn("Late", res.data["error"])

    def test_teacher_owns_priority_and_status(self):
        assignment = Assignment.objects.create(
            classroom=self.classroom,
            title="Priority lab",
            description="do it",
            deadline=timezone.now() + timedelta(days=2),
            created_by=self.teacher,
        )
        row = StudentAssignment.objects.create(
            assignment=assignment,
            student=self.student,
            estimated_hours=2,
            priority=StudentAssignment.Priority.MEDIUM,
            status=StudentAssignment.Status.ASSIGNED,
        )

        self.client.force_authenticate(self.student)
        denied = self.client.patch(
            f"/api/assignments/student/{row.id}/",
            {"priority": "high"},
            format="json",
        )
        self.assertEqual(denied.status_code, 400)
        self.assertIn("teacher", denied.data["error"].lower())

        student_manage = self.client.patch(
            f"/api/assignments/student/{row.id}/manage/",
            {"priority": "high", "status": "in_progress"},
            format="json",
        )
        self.assertEqual(student_manage.status_code, 403)

        self.client.force_authenticate(self.teacher)
        ok = self.client.patch(
            f"/api/assignments/student/{row.id}/manage/",
            {"priority": "high", "status": "in_progress"},
            format="json",
        )
        self.assertEqual(ok.status_code, 200)
        self.assertEqual(ok.data["priority"], "high")
        self.assertEqual(ok.data["status"], "in_progress")
        row.refresh_from_db()
        self.assertEqual(row.priority, StudentAssignment.Priority.HIGH)
        self.assertEqual(row.status, StudentAssignment.Status.IN_PROGRESS)

        self.client.force_authenticate(self.student)
        hours_ok = self.client.patch(
            f"/api/assignments/student/{row.id}/",
            {"student_adjusted_hours": 3.5},
            format="json",
        )
        self.assertEqual(hours_ok.status_code, 200)
        row.refresh_from_db()
        self.assertEqual(row.student_adjusted_hours, 3.5)

    def test_mcq_autograde(self):
        from quizzes.models import Choice, Question, Quiz

        quiz = Quiz.objects.create(
            classroom=self.classroom,
            title="Q",
            created_by=self.teacher,
            time_limit_minutes=10,
            max_score=5,
        )
        q = Question.objects.create(quiz=quiz, qtype="mcq", prompt="2+2", points=5)
        right = Choice.objects.create(question=q, text="4", is_correct=True)
        Choice.objects.create(question=q, text="5", is_correct=False)
        self.client.force_authenticate(self.student)
        start = self.client.post(f"/api/quizzes/{quiz.id}/start/")
        self.assertEqual(start.status_code, 200)
        res = self.client.post(
            f"/api/quizzes/{quiz.id}/submit/",
            {"answers": [{"question": q.id, "choice": right.id}]},
            format="json",
        )
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.data["auto_score"], 5)
        self.assertEqual(res.data["score"], 5)

    @override_settings(EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend")
    def test_announcement_notifies(self):
        self.client.force_authenticate(self.teacher)
        res = self.client.post(
            "/api/communication/announcements/",
            {"classroom": self.classroom.id, "title": "Hi", "body": "Read this"},
            format="json",
        )
        self.assertEqual(res.status_code, 201)
        self.assertTrue(
            Notification.objects.filter(user=self.student, title__icontains="Hi").exists()
        )

    def test_gradebook_weights(self):
        from gradebook.services import class_gradebook
        from quizzes.models import Quiz, QuizAttempt

        assignment = Assignment.objects.create(
            classroom=self.classroom,
            title="A",
            description="a",
            deadline=timezone.now() + timedelta(days=1),
            created_by=self.teacher,
            max_score=100,
        )
        row = StudentAssignment.objects.create(
            assignment=assignment, student=self.student, estimated_hours=1
        )
        from assignments.models import Submission

        Submission.objects.create(student_assignment=row, grade=80)
        quiz = Quiz.objects.create(
            classroom=self.classroom, title="Q", created_by=self.teacher, max_score=10, published=True
        )
        QuizAttempt.objects.create(
            quiz=quiz, student=self.student, submitted_at=timezone.now(), score=8, auto_score=8
        )
        data = class_gradebook(self.classroom)
        self.assertEqual(data["rows"][0]["assignment_pct"], 80)
        self.assertEqual(data["rows"][0]["quiz_pct"], 80)
        self.assertEqual(data["rows"][0]["final"], 80)

    def test_material_download_increments(self):
        from content.models import Material

        material = Material.objects.create(
            classroom=self.classroom,
            title="Link",
            kind=Material.Kind.LINK,
            url="https://example.com",
        )
        self.client.force_authenticate(self.student)
        res = self.client.get(f"/api/content/{material.id}/download/")
        self.assertEqual(res.status_code, 200)
        material.refresh_from_db()
        self.assertEqual(material.download_count, 1)

