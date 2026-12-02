from django.utils import timezone


def estimate_hours(assignment):
    """Rule-based completion-time estimate (viva-safe, not ML)."""
    if assignment.teacher_suggested_hours:
        return max(0.5, round(float(assignment.teacher_suggested_hours), 1))

    words = len((assignment.description or "").split())
    try:
        attachments = assignment.attachments.count()
    except Exception:
        attachments = 0
    delta = assignment.deadline - timezone.now()
    days_until = max(1, min(7, max(delta.days, 1)))
    hours = (words / 150) + (attachments * 0.5) + (days_until * 0.5)
    return max(1.0, round(hours, 1))


def mark_overdue():
    from .models import StudentAssignment

    now = timezone.now()
    qs = StudentAssignment.objects.filter(
        assignment__deadline__lt=now,
    ).exclude(
        status__in=[
            StudentAssignment.Status.COMPLETED,
            StudentAssignment.Status.SUBMITTED,
        ]
    )
    updated = qs.exclude(status=StudentAssignment.Status.OVERDUE).update(
        status=StudentAssignment.Status.OVERDUE
    )
    return updated
