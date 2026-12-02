from django.http import FileResponse
from rest_framework import serializers
from rest_framework.parsers import FormParser, JSONParser, MultiPartParser
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from classrooms.access import can_manage_class, can_view_class, scope_by_class_access
from classrooms.models import Classroom
from .models import Material, MaterialDownload


class MaterialSerializer(serializers.ModelSerializer):
    file_url = serializers.SerializerMethodField()
    section_title = serializers.CharField(source="section.title", read_only=True, default="")

    class Meta:
        model = Material
        fields = (
            "id",
            "classroom",
            "section",
            "section_title",
            "title",
            "kind",
            "url",
            "file_url",
            "order",
            "download_count",
            "created_at",
        )
        read_only_fields = ("id", "download_count", "created_at", "file_url")

    def get_file_url(self, obj):
        if not obj.file:
            return None
        request = self.context.get("request")
        if request:
            return request.build_absolute_uri(f"/api/content/{obj.id}/download/")
        return f"/api/content/{obj.id}/download/"


class MaterialListCreateView(APIView):
    permission_classes = [IsAuthenticated]
    parser_classes = [MultiPartParser, FormParser, JSONParser]

    def get(self, request):
        classroom_id = request.query_params.get("classroom")
        qs = Material.objects.select_related("section", "classroom")
        if classroom_id:
            qs = qs.filter(classroom_id=classroom_id)
        qs = scope_by_class_access(qs, request.user)
        return Response(MaterialSerializer(qs, many=True, context={"request": request}).data)

    def post(self, request):
        if not request.user.can_staff_classes():
            return Response({"error": "Teachers only."}, status=403)
        serializer = MaterialSerializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        classroom = serializer.validated_data["classroom"]
        if not can_manage_class(request.user, classroom):
            return Response({"error": "Forbidden."}, status=403)
        material = serializer.save()
        f = request.FILES.get("file")
        if f:
            material.file = f
            material.kind = Material.Kind.FILE
            material.save()
        return Response(MaterialSerializer(material, context={"request": request}).data, status=201)


class MaterialDownloadView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, pk):
        try:
            material = Material.objects.select_related("classroom").get(pk=pk)
        except Material.DoesNotExist:
            return Response({"error": "Not found."}, status=404)
        if not can_view_class(request.user, material.classroom):
            return Response({"error": "Forbidden."}, status=403)
        if material.kind == Material.Kind.LINK:
            material.download_count += 1
            material.save(update_fields=["download_count"])
            MaterialDownload.objects.create(material=material, user=request.user)
            return Response({"url": material.url})
        if not material.file:
            return Response({"error": "No file uploaded."}, status=404)
        material.download_count += 1
        material.save(update_fields=["download_count"])
        MaterialDownload.objects.create(material=material, user=request.user)
        return FileResponse(material.file.open("rb"), as_attachment=True, filename=material.file.name.split("/")[-1])


class MaterialDeleteView(APIView):
    permission_classes = [IsAuthenticated]

    def delete(self, request, pk):
        try:
            material = Material.objects.select_related("classroom").get(pk=pk)
        except Material.DoesNotExist:
            return Response({"error": "Not found."}, status=404)
        if not can_manage_class(request.user, material.classroom):
            return Response({"error": "Forbidden."}, status=403)
        material.delete()
        return Response(status=204)
