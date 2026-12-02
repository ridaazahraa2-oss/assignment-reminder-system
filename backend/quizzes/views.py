from django.db.models import Count
from django.utils import timezone
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from classrooms.access import can_manage_class, can_view_class, scope_by_class_access
from classrooms.models import Classroom, Enrollment
from .models import AttemptAnswer, Question, Quiz, QuizAttempt
from .serializers import (
    QuestionSerializer,
    QuizAttemptSerializer,
    QuizListSerializer,
    QuizSerializer,
    StudentChoiceSerializer,
)
from .services import grade_attempt, remaining_seconds


class QuizListCreateView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        classroom_id = request.query_params.get("classroom")
        qs = Quiz.objects.select_related("classroom").annotate(
            question_count=Count("questions")
        )
        if classroom_id:
            qs = qs.filter(classroom_id=classroom_id)
        if request.user.is_student() and not request.user.can_manage_all_classes():
            qs = qs.filter(
                published=True,
                classroom__enrollments__student=request.user,
            )
        else:
            qs = scope_by_class_access(qs, request.user)
        return Response(QuizListSerializer(qs, many=True, context={"request": request}).data)

    def post(self, request):
        if not request.user.can_staff_classes():
            return Response({"error": "Teachers only."}, status=403)
        serializer = QuizSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        classroom = serializer.validated_data["classroom"]
        if not can_manage_class(request.user, classroom):
            return Response({"error": "Forbidden."}, status=403)
        quiz = serializer.save(created_by=request.user)
        return Response(QuizSerializer(quiz).data, status=201)


class QuizDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, pk):
        try:
            quiz = Quiz.objects.prefetch_related("questions__choices").get(pk=pk)
        except Quiz.DoesNotExist:
            return Response({"error": "Quiz not found."}, status=404)
        if not can_view_class(request.user, quiz.classroom):
            return Response({"error": "Forbidden."}, status=403)
        if request.user.is_student():
            data = QuizSerializer(quiz).data
            for q in data["questions"]:
                q.pop("choices", None)
                question = quiz.questions.get(id=q["id"])
                q["choices"] = StudentChoiceSerializer(question.choices.all(), many=True).data
            return Response(data)
        return Response(QuizSerializer(quiz).data)

    def patch(self, request, pk):
        try:
            quiz = Quiz.objects.get(pk=pk)
        except Quiz.DoesNotExist:
            return Response({"error": "Quiz not found."}, status=404)
        if not can_manage_class(request.user, quiz.classroom):
            return Response({"error": "Forbidden."}, status=403)
        serializer = QuizSerializer(quiz, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(QuizSerializer(quiz).data)

    def delete(self, request, pk):
        try:
            quiz = Quiz.objects.get(pk=pk)
        except Quiz.DoesNotExist:
            return Response({"error": "Quiz not found."}, status=404)
        if not can_manage_class(request.user, quiz.classroom):
            return Response({"error": "Forbidden."}, status=403)
        quiz.delete()
        return Response(status=204)


class StartQuizView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        if not request.user.is_student():
            return Response({"error": "Students only."}, status=403)
        try:
            quiz = Quiz.objects.prefetch_related("questions__choices").get(pk=pk, published=True)
        except Quiz.DoesNotExist:
            return Response({"error": "Quiz not found."}, status=404)
        if not Enrollment.objects.filter(classroom=quiz.classroom, student=request.user).exists():
            return Response({"error": "You are not enrolled."}, status=403)
        now = timezone.now()
        if quiz.start_at and now < quiz.start_at:
            return Response({"error": "Quiz has not started yet."}, status=400)
        if quiz.end_at and now > quiz.end_at:
            return Response({"error": "Quiz window has closed."}, status=400)
        attempt, _ = QuizAttempt.objects.get_or_create(quiz=quiz, student=request.user)
        if attempt.is_submitted:
            return Response({"error": "You already submitted this quiz."}, status=400)
        if remaining_seconds(attempt) <= 0:
            attempt.submitted_at = timezone.now()
            attempt.save(update_fields=["submitted_at"])
            grade_attempt(attempt)
            return Response({"error": "Time is up. Attempt was submitted."}, status=400)
        payload = QuizAttemptSerializer(attempt).data
        payload["remaining_seconds"] = remaining_seconds(attempt)
        payload["questions"] = []
        for q in quiz.questions.all():
            item = QuestionSerializer(q).data
            item["choices"] = StudentChoiceSerializer(q.choices.all(), many=True).data
            payload["questions"].append(item)
        return Response(payload)


class SubmitQuizView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        try:
            attempt = QuizAttempt.objects.select_related("quiz").get(
                quiz_id=pk, student=request.user
            )
        except QuizAttempt.DoesNotExist:
            return Response({"error": "Start the quiz first."}, status=400)
        if attempt.is_submitted:
            return Response({"error": "Already submitted."}, status=400)
        answers = request.data.get("answers") or []
        for item in answers:
            qid = item.get("question")
            try:
                question = attempt.quiz.questions.get(pk=qid)
            except Question.DoesNotExist:
                continue
            AttemptAnswer.objects.update_or_create(
                attempt=attempt,
                question=question,
                defaults={
                    "choice_id": item.get("choice"),
                    "text": item.get("text") or "",
                },
            )
        attempt.submitted_at = timezone.now()
        attempt.save(update_fields=["submitted_at"])
        grade_attempt(attempt)
        data = QuizAttemptSerializer(attempt).data
        data["remaining_seconds"] = 0
        return Response(data)


class QuizResultsView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, pk):
        try:
            quiz = Quiz.objects.get(pk=pk)
        except Quiz.DoesNotExist:
            return Response({"error": "Quiz not found."}, status=404)
        if request.user.is_student():
            attempt = QuizAttempt.objects.filter(
                quiz=quiz, student=request.user, submitted_at__isnull=False
            ).prefetch_related("answers").first()
            if not attempt:
                return Response({"error": "No submitted attempt."}, status=404)
            return Response(QuizAttemptSerializer(attempt).data)
        if not can_manage_class(request.user, quiz.classroom):
            return Response({"error": "Forbidden."}, status=403)
        attempts = quiz.attempts.filter(submitted_at__isnull=False).select_related("student")
        return Response(
            [
                {
                    "id": a.id,
                    "student_id": a.student_id,
                    "name": a.student.name,
                    "email": a.student.email,
                    "score": a.score,
                    "auto_score": a.auto_score,
                    "submitted_at": a.submitted_at,
                    "answers": [
                        {
                            "id": ans.id,
                            "question": ans.question_id,
                            "qtype": ans.question.qtype,
                            "prompt": ans.question.prompt,
                            "text": ans.text,
                            "choice": ans.choice_id,
                            "awarded_points": ans.awarded_points,
                            "points": ans.question.points,
                        }
                        for ans in a.answers.select_related("question")
                    ],
                }
                for a in attempts
            ]
        )


class GradeAttemptView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        try:
            attempt = QuizAttempt.objects.select_related("quiz").get(pk=pk)
        except QuizAttempt.DoesNotExist:
            return Response({"error": "Not found."}, status=404)
        if not can_manage_class(request.user, attempt.quiz.classroom):
            return Response({"error": "Forbidden."}, status=403)
        for item in request.data.get("answers") or []:
            ans = attempt.answers.filter(question_id=item.get("question")).first()
            if not ans:
                continue
            if ans.question.qtype in (Question.Type.SHORT, Question.Type.ESSAY):
                ans.awarded_points = float(item.get("awarded_points") or 0)
                ans.save(update_fields=["awarded_points"])
        grade_attempt(attempt)
        return Response(QuizAttemptSerializer(attempt).data)
