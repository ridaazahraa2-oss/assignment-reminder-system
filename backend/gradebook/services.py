from io import BytesIO

from django.http import HttpResponse
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet

from assignments.models import Assignment, StudentAssignment
from quizzes.models import Quiz, QuizAttempt
from .models import GradeComment


def class_gradebook(classroom):
    aw = classroom.assignment_weight or 60
    qw = classroom.quiz_weight or 40
    total_w = aw + qw or 100
    students = [e.student for e in classroom.enrollments.select_related("student")]
    assignments = list(Assignment.objects.filter(classroom=classroom))
    quizzes = list(Quiz.objects.filter(classroom=classroom, published=True))
    rows = []
    for student in students:
        a_scores = []
        for assignment in assignments:
            row = StudentAssignment.objects.filter(
                assignment=assignment, student=student
            ).first()
            sub = row.submissions.first() if row else None
            if sub and sub.grade is not None and assignment.max_score:
                a_scores.append((sub.grade / assignment.max_score) * 100)
        q_scores = []
        for quiz in quizzes:
            attempt = QuizAttempt.objects.filter(
                quiz=quiz, student=student, submitted_at__isnull=False
            ).first()
            if attempt and attempt.score is not None and quiz.max_score:
                q_scores.append((attempt.score / quiz.max_score) * 100)
        assignment_pct = round(sum(a_scores) / len(a_scores), 1) if a_scores else None
        quiz_pct = round(sum(q_scores) / len(q_scores), 1) if q_scores else None
        parts = []
        weights = []
        if assignment_pct is not None:
            parts.append(assignment_pct * aw)
            weights.append(aw)
        if quiz_pct is not None:
            parts.append(quiz_pct * qw)
            weights.append(qw)
        final = round(sum(parts) / sum(weights), 1) if weights else None
        comment = GradeComment.objects.filter(classroom=classroom, student=student).first()
        rows.append(
            {
                "student_id": student.id,
                "name": student.name,
                "email": student.email,
                "assignment_pct": assignment_pct,
                "quiz_pct": quiz_pct,
                "final": final,
                "comment": comment.comment if comment else "",
            }
        )
    return {
        "classroom_id": classroom.id,
        "classroom_name": classroom.name,
        "assignment_weight": aw,
        "quiz_weight": qw,
        "rows": rows,
    }


def gradebook_pdf(classroom, stats):
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=landscape(A4), title="Gradebook")
    styles = getSampleStyleSheet()
    story = [
        Paragraph(f"Gradebook — {stats['classroom_name']}", styles["Title"]),
        Paragraph(
            f"Assignments {stats['assignment_weight']}% · Quizzes {stats['quiz_weight']}%",
            styles["Normal"],
        ),
        Spacer(1, 12),
    ]
    data = [["Student", "Email", "Assignments %", "Quizzes %", "Final", "Comment"]]
    for r in stats["rows"]:
        data.append(
            [
                r["name"],
                r["email"],
                str(r["assignment_pct"] if r["assignment_pct"] is not None else "—"),
                str(r["quiz_pct"] if r["quiz_pct"] is not None else "—"),
                str(r["final"] if r["final"] is not None else "—"),
                r["comment"] or "",
            ]
        )
    table = Table(data, repeatRows=1)
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1b365d")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#cbd5e1")),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 9),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )
    story.append(table)
    doc.build(story)
    pdf = buffer.getvalue()
    buffer.close()
    response = HttpResponse(pdf, content_type="application/pdf")
    response["Content-Disposition"] = (
        f'attachment; filename="gradebook-{classroom.id}.pdf"'
    )
    return response
