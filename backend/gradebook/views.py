import csv

from django.http import HttpResponse
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from classrooms.access import can_manage_class, can_view_class
from classrooms.models import Classroom
from .models import GradeComment
from .services import class_gradebook, gradebook_pdf


class GradebookView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        classroom_id = request.query_params.get("classroom")
        if not classroom_id:
            return Response({"error": "classroom is required."}, status=400)
        try:
            classroom = Classroom.objects.get(pk=classroom_id)
        except Classroom.DoesNotExist:
            return Response({"error": "Class not found."}, status=404)
        if not can_view_class(request.user, classroom):
            return Response({"error": "Forbidden."}, status=403)
        data = class_gradebook(classroom)
        if request.user.is_student():
            data["rows"] = [r for r in data["rows"] if r["student_id"] == request.user.id]
        fmt = request.query_params.get("format")
        if fmt == "csv" and can_manage_class(request.user, classroom):
            response = HttpResponse(content_type="text/csv")
            response["Content-Disposition"] = (
                f'attachment; filename="gradebook-{classroom.id}.csv"'
            )
            writer = csv.writer(response)
            writer.writerow(["Student", "Email", "Assignments %", "Quizzes %", "Final", "Comment"])
            for r in data["rows"]:
                writer.writerow(
                    [
                        r["name"],
                        r["email"],
                        r["assignment_pct"],
                        r["quiz_pct"],
                        r["final"],
                        r["comment"],
                    ]
                )
            return response
        if fmt == "pdf" and can_manage_class(request.user, classroom):
            return gradebook_pdf(classroom, data)
        return Response(data)

    def post(self, request):
        classroom_id = request.data.get("classroom")
        student_id = request.data.get("student")
        comment = request.data.get("comment", "")
        try:
            classroom = Classroom.objects.get(pk=classroom_id)
        except Classroom.DoesNotExist:
            return Response({"error": "Class not found."}, status=404)
        if not can_manage_class(request.user, classroom):
            return Response({"error": "Forbidden."}, status=403)
        obj, _ = GradeComment.objects.update_or_create(
            classroom=classroom,
            student_id=student_id,
            defaults={"comment": comment},
        )
        return Response({"student": obj.student_id, "comment": obj.comment})
