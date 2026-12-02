from datetime import timedelta

from django.db.models import Count, Q
from django.utils import timezone

from assignments.models import StudentAssignment
from quizzes.models import QuizAttempt


def _range_for(period):
    now = timezone.now()
    if period == "monthly":
        start = now - timedelta(days=30)
    else:
        start = now - timedelta(days=7)
    return start, now


def student_stats(user, period="weekly"):
    start, end = _range_for(period)
    qs = StudentAssignment.objects.filter(student=user)
    window = qs.filter(assignment__deadline__gte=start, assignment__deadline__lte=end)
    total = qs.count()
    completed = qs.filter(status=StudentAssignment.Status.COMPLETED).count()
    overdue = qs.filter(status=StudentAssignment.Status.OVERDUE).count()
    in_progress = qs.filter(status=StudentAssignment.Status.IN_PROGRESS).count()
    assigned = qs.filter(status=StudentAssignment.Status.ASSIGNED).count()
    quizzes_taken = QuizAttempt.objects.filter(
        student=user, submitted_at__isnull=False
    ).count()
    completion_rate = round((completed / total) * 100, 1) if total else 0
    return {
        "period": period,
        "total": total,
        "completed": completed,
        "overdue": overdue,
        "in_progress": in_progress,
        "assigned": assigned,
        "quizzes_taken": quizzes_taken,
        "completion_rate": completion_rate,
        "window_total": window.count(),
        "window_completed": window.filter(
            status=StudentAssignment.Status.COMPLETED
        ).count(),
        "window_overdue": window.filter(
            status=StudentAssignment.Status.OVERDUE
        ).count(),
        "trend": _daily_trend(qs, start, end),
        "by_priority": list(
            qs.values("priority").annotate(count=Count("id")).order_by("priority")
        ),
        "by_subject": list(
            qs.values("assignment__classroom__subject__name")
            .annotate(
                count=Count("id"),
                completed=Count(
                    "id", filter=Q(status=StudentAssignment.Status.COMPLETED)
                ),
                overdue=Count("id", filter=Q(status=StudentAssignment.Status.OVERDUE)),
            )
            .order_by("assignment__classroom__subject__name")
        ),
    }


def teacher_stats(user, period="weekly", classroom_id=None):
    start, end = _range_for(period)
    if user.can_manage_all_classes():
        qs = StudentAssignment.objects.all()
    else:
        qs = StudentAssignment.objects.filter(assignment__created_by=user)
    if classroom_id:
        qs = qs.filter(assignment__classroom_id=classroom_id)
    window = qs.filter(assignment__deadline__gte=start, assignment__deadline__lte=end)
    total = qs.count()
    completed = qs.filter(status=StudentAssignment.Status.COMPLETED).count()
    overdue = qs.filter(status=StudentAssignment.Status.OVERDUE).count()
    in_progress = qs.filter(status=StudentAssignment.Status.IN_PROGRESS).count()
    completion_rate = round((completed / total) * 100, 1) if total else 0
    return {
        "period": period,
        "total": total,
        "completed": completed,
        "overdue": overdue,
        "in_progress": in_progress,
        "completion_rate": completion_rate,
        "window_total": window.count(),
        "window_completed": window.filter(
            status=StudentAssignment.Status.COMPLETED
        ).count(),
        "window_overdue": window.filter(
            status=StudentAssignment.Status.OVERDUE
        ).count(),
        "trend": _daily_trend(qs, start, end),
        "by_class": list(
            qs.values("assignment__classroom__name", "assignment__classroom__subject__name")
            .annotate(
                count=Count("id"),
                completed=Count(
                    "id", filter=Q(status=StudentAssignment.Status.COMPLETED)
                ),
                overdue=Count("id", filter=Q(status=StudentAssignment.Status.OVERDUE)),
            )
            .order_by("assignment__classroom__name")
        ),
    }


def _daily_trend(qs, start, end):
    days = []
    cursor = start.date()
    end_date = end.date()
    while cursor <= end_date:
        day_qs = qs.filter(assignment__deadline__date=cursor)
        days.append(
            {
                "date": cursor.isoformat(),
                "due": day_qs.count(),
                "completed": day_qs.filter(
                    status=StudentAssignment.Status.COMPLETED
                ).count(),
                "overdue": day_qs.filter(
                    status=StudentAssignment.Status.OVERDUE
                ).count(),
            }
        )
        cursor = cursor + timedelta(days=1)
    return days
