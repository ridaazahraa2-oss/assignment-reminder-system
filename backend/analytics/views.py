from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .pdf import build_pdf
from .services import student_stats, teacher_stats


class AnalyticsView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        period = request.query_params.get("period", "weekly")
        if period not in {"weekly", "monthly"}:
            period = "weekly"
        classroom_id = request.query_params.get("classroom")
        if request.user.is_student() and not request.user.can_manage_all_classes():
            data = student_stats(request.user, period=period)
        elif request.user.can_view_reports():
            data = teacher_stats(request.user, period=period, classroom_id=classroom_id)
        else:
            return Response({"error": "Forbidden."}, status=403)
        return Response(data)


class AnalyticsPdfView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        period = request.query_params.get("period", "weekly")
        if period not in {"weekly", "monthly"}:
            period = "weekly"
        classroom_id = request.query_params.get("classroom")
        if request.user.is_student() and not request.user.can_manage_all_classes():
            stats = student_stats(request.user, period=period)
            role = "Student"
        elif request.user.can_view_reports():
            stats = teacher_stats(request.user, period=period, classroom_id=classroom_id)
            role = "Admin" if request.user.is_admin() else "Teacher"
        else:
            return Response({"error": "Forbidden."}, status=403)
        return build_pdf(request.user, stats, role)
