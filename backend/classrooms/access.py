from .models import Classroom, Enrollment


def can_manage_class(user, classroom):
    if not user or not getattr(user, "is_authenticated", False):
        return False
    if user.can_manage_all_classes():
        return True
    return classroom.teacher_id == user.id


def can_view_class(user, classroom):
    if can_manage_class(user, classroom):
        return True
    return Enrollment.objects.filter(classroom=classroom, student=user).exists()


def visible_classrooms(user):
    if user.can_manage_all_classes():
        return Classroom.objects.all()
    if user.is_teacher():
        return Classroom.objects.filter(teacher=user)
    return Classroom.objects.filter(enrollments__student=user)


def scope_by_class_access(qs, user, classroom_lookup="classroom"):
    if user.can_manage_all_classes():
        return qs
    if user.is_teacher():
        return qs.filter(**{f"{classroom_lookup}__teacher": user})
    if user.is_student():
        return qs.filter(**{f"{classroom_lookup}__enrollments__student": user}).distinct()
    return qs.none()
