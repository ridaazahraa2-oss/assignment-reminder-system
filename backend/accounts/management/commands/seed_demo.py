from datetime import timedelta

from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand
from django.utils import timezone

from accounts.models import User
from assignments.models import Assignment, StudentAssignment, Submission, SubmissionFile
from assignments.services import estimate_hours
from classrooms.models import Classroom, CourseSection, Department, Enrollment, Subject
from communication.models import Announcement, Forum, ForumPost, ForumTopic
from content.models import Material
from quizzes.models import Choice, Question, Quiz


class Command(BaseCommand):
    help = "Create demo admin, teacher, student, class, assignment, quiz, and materials."

    def handle(self, *args, **options):
        admin, _ = User.objects.get_or_create(
            email="admin@ars.edu",
            defaults={
                "name": "ARS Admin",
                "role": User.Role.ADMIN,
                "is_staff": True,
                "is_superuser": True,
            },
        )
        admin.role = User.Role.ADMIN
        admin.is_staff = True
        admin.is_superuser = True
        admin.set_password("Admin123!")
        admin.save()

        teacher, _ = User.objects.get_or_create(
            email="teacher@ars.edu",
            defaults={"name": "Sara Ahmed", "role": User.Role.TEACHER},
        )
        teacher.set_password("Teacher123!")
        teacher.save()

        student, _ = User.objects.get_or_create(
            email="student@ars.edu",
            defaults={"name": "Ali Hassan", "role": User.Role.STUDENT},
        )
        student.set_password("Student123!")
        student.save()

        def ensure_dept(name, code, description):
            dept, created = Department.objects.get_or_create(
                name=name,
                defaults={"code": code, "description": description},
            )
            if not created and (not dept.code.isdigit() or dept.code != code):
                if not Department.objects.filter(code=code).exclude(pk=dept.pk).exists():
                    dept.code = code
                    dept.description = dept.description or description
                    dept.save()
            return dept

        cs = ensure_dept("Computer Science", "1", "Computing programmes")
        ensure_dept("Information Technology", "2", "IT programmes")
        ensure_dept("Software Engineering", "3", "SE programmes")

        def ensure_subject(name, department):
            subject, created = Subject.objects.get_or_create(
                department=department,
                name=name,
                defaults={"description": ""},
            )
            return subject

        se_subject = ensure_subject("Software Engineering", cs)
        ensure_subject("Programming Fundamentals", cs)

        classroom, _ = Classroom.objects.get_or_create(
            teacher=teacher,
            name="BSCS Final Year",
            defaults={
                "subject": se_subject,
                "department": cs,
                "category": Classroom.Category.SE,
                "start_date": timezone.now().date(),
                "assignment_weight": 60,
                "quiz_weight": 40,
            },
        )
        if classroom.subject_id != se_subject.id or classroom.department_id != cs.id:
            classroom.subject = se_subject
            classroom.department = cs
            classroom.save(update_fields=["subject", "department"])
        Enrollment.objects.get_or_create(student=student, classroom=classroom)
        section, _ = CourseSection.objects.get_or_create(
            classroom=classroom,
            title="Week 1 — Requirements",
            defaults={"week_or_topic": "Week 1", "order": 1},
        )

        assignment, created = Assignment.objects.get_or_create(
            classroom=classroom,
            title="SRS Implementation Demo",
            defaults={
                "description": (
                    "Implement the Assignment Reminder System modules discussed in class. "
                    "Include priority management, reminder severity, and a short analytics screenshot. "
                    "Submit a PDF report and your GitHub repository link."
                ),
                "deadline": timezone.now() + timedelta(hours=20),
                "teacher_suggested_hours": 4,
                "created_by": teacher,
                "max_score": 100,
                "allow_late": False,
            },
        )
        if not created:
            assignment.deadline = timezone.now() + timedelta(hours=20)
            assignment.allow_late = False
            assignment.save(update_fields=["deadline", "allow_late"])

        hours = estimate_hours(assignment)
        row, _ = StudentAssignment.objects.get_or_create(
            assignment=assignment,
            student=student,
            defaults={
                "estimated_hours": hours,
                "priority": StudentAssignment.Priority.HIGH,
            },
        )

        if not row.submissions.exists():
            submission = Submission.objects.create(student_assignment=row, is_late=False)
            SubmissionFile.objects.create(
                submission=submission,
                file=ContentFile(b"Demo submission", name="demo.txt"),
                original_name="demo.txt",
                size=15,
            )
            row.status = StudentAssignment.Status.SUBMITTED
            row.save(update_fields=["status"])

        Material.objects.get_or_create(
            classroom=classroom,
            title="IEEE SRS template",
            defaults={
                "kind": Material.Kind.LINK,
                "url": "https://en.wikipedia.org/wiki/Software_requirements_specification",
                "section": section,
            },
        )

        quiz, qcreated = Quiz.objects.get_or_create(
            classroom=classroom,
            title="SE basics quiz",
            defaults={
                "instructions": "Answer the objective questions. 10 minutes.",
                "time_limit_minutes": 10,
                "max_score": 10,
                "published": True,
                "created_by": teacher,
                "section": section,
            },
        )
        if qcreated or not quiz.questions.exists():
            quiz.questions.all().delete()
            q1 = Question.objects.create(
                quiz=quiz, qtype=Question.Type.MCQ, prompt="Which is a functional requirement?", points=5, order=1
            )
            Choice.objects.create(question=q1, text="The system shall send deadline reminders", is_correct=True)
            Choice.objects.create(question=q1, text="The UI should look modern", is_correct=False)
            q2 = Question.objects.create(
                quiz=quiz, qtype=Question.Type.TRUE_FALSE, prompt="ARS is a full LMS clone of Moodle.", points=5, order=2
            )
            Choice.objects.create(question=q2, text="True", is_correct=False)
            Choice.objects.create(question=q2, text="False", is_correct=True)

        Announcement.objects.get_or_create(
            classroom=classroom,
            title="Welcome to SE",
            defaults={"author": teacher, "body": "Join the forum and complete Week 1 materials."},
        )
        forum, _ = Forum.objects.get_or_create(classroom=classroom, defaults={"title": "SE forum"})
        if not forum.topics.exists():
            topic = ForumTopic.objects.create(forum=forum, author=teacher, title="Introduce yourself")
            ForumPost.objects.create(topic=topic, author=teacher, body="Post a short intro and your FYP topic.")

        self.stdout.write(self.style.SUCCESS("Demo accounts ready:"))
        self.stdout.write("  Admin    admin@ars.edu / Admin123!")
        self.stdout.write("  Teacher  teacher@ars.edu / Teacher123!")
        self.stdout.write("  Student  student@ars.edu / Student123!")
        self.stdout.write(f"  Join code: {classroom.join_code}")
