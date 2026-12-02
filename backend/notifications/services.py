from django.conf import settings
from django.core.mail import send_mail
from django.utils import timezone

from assignments.models import StudentAssignment
from .models import Notification, ReminderLog

SEVERITY_LABEL = {
    Notification.Severity.HIGH: "High (due within 24 hours)",
    Notification.Severity.MEDIUM: "Medium (due within 3 days)",
    Notification.Severity.LOW: "Low (due within 7 days)",
}


def compute_severity(deadline, priority, now=None):
    """Return high/medium/low or None if outside the 7-day window."""
    now = now or timezone.now()
    hours_left = (deadline - now).total_seconds() / 3600
    if hours_left < 0:
        return None
    if hours_left <= 24:
        severity = Notification.Severity.HIGH
    elif hours_left <= 72:
        severity = Notification.Severity.MEDIUM
    elif hours_left <= 168:
        severity = Notification.Severity.LOW
    else:
        return None

    if priority == StudentAssignment.Priority.HIGH:
        if severity == Notification.Severity.LOW:
            severity = Notification.Severity.MEDIUM
        elif severity == Notification.Severity.MEDIUM:
            severity = Notification.Severity.HIGH
    return severity


def generate_reminders(now=None):
    from assignments.services import mark_overdue

    now = now or timezone.now()
    mark_overdue()
    created = 0
    rows = StudentAssignment.objects.select_related(
        "assignment", "student", "assignment__classroom"
    ).exclude(
        status__in=[
            StudentAssignment.Status.COMPLETED,
            StudentAssignment.Status.SUBMITTED,
        ]
    )

    for row in rows:
        hours_left = (row.assignment.deadline - now).total_seconds() / 3600
        if hours_left < 0:
            severity = Notification.Severity.OVERDUE
        else:
            severity = compute_severity(row.assignment.deadline, row.priority, now=now)
        if not severity:
            continue
        if ReminderLog.objects.filter(student_assignment=row, severity=severity).exists():
            continue

        hours = max(0, (row.assignment.deadline - now).total_seconds() / 3600)
        if severity == Notification.Severity.OVERDUE:
            title = f"Overdue: {row.assignment.title}"
            message = (
                f"{row.assignment.title} ({row.assignment.classroom.subject.name if row.assignment.classroom.subject_id else ''}) is overdue. "
                f"Deadline was {row.assignment.deadline.strftime('%d %b %Y %H:%M')}."
            )
        else:
            title = f"{severity.title()} reminder: {row.assignment.title}"
            message = (
                f"{row.assignment.title} ({row.assignment.classroom.subject.name if row.assignment.classroom.subject_id else ''}) is due "
                f"{row.assignment.deadline.strftime('%d %b %Y %H:%M')}. "
                f"About {hours:.1f} hours remaining. Priority: {row.priority}."
            )
        Notification.objects.create(
            user=row.student,
            assignment=row.assignment,
            title=title,
            message=message,
            severity=severity,
            channel=Notification.Channel.IN_APP,
        )
        if row.student.email_notifications:
            send_mail(
                subject=f"[ARS] {title}",
                message=message,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[row.student.email],
                fail_silently=True,
            )
            Notification.objects.create(
                user=row.student,
                assignment=row.assignment,
                title=title,
                message=message,
                severity=severity,
                channel=Notification.Channel.EMAIL,
            )
        ReminderLog.objects.create(student_assignment=row, severity=severity)
        created += 1
    return created
