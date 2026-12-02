from rest_framework import serializers

from .models import AttemptAnswer, Choice, Question, Quiz, QuizAttempt


class ChoiceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Choice
        fields = ("id", "text", "is_correct")


class StudentChoiceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Choice
        fields = ("id", "text")


class QuestionSerializer(serializers.ModelSerializer):
    choices = ChoiceSerializer(many=True, required=False)

    class Meta:
        model = Question
        fields = ("id", "qtype", "prompt", "points", "order", "choices")


class QuizSerializer(serializers.ModelSerializer):
    questions = QuestionSerializer(many=True, required=False)
    classroom_name = serializers.CharField(source="classroom.name", read_only=True)

    class Meta:
        model = Quiz
        fields = (
            "id",
            "classroom",
            "classroom_name",
            "section",
            "title",
            "instructions",
            "start_at",
            "end_at",
            "time_limit_minutes",
            "max_score",
            "published",
            "created_at",
            "questions",
        )
        read_only_fields = ("id", "created_at")

    def create(self, validated_data):
        questions = validated_data.pop("questions", [])
        quiz = Quiz.objects.create(**validated_data)
        self._save_questions(quiz, questions)
        return quiz

    def update(self, instance, validated_data):
        questions = validated_data.pop("questions", None)
        for k, v in validated_data.items():
            setattr(instance, k, v)
        instance.save()
        if questions is not None:
            instance.questions.all().delete()
            self._save_questions(instance, questions)
        return instance

    def _save_questions(self, quiz, questions):
        for i, qdata in enumerate(questions, start=1):
            choices = qdata.pop("choices", [])
            qdata.setdefault("order", i)
            question = Question.objects.create(quiz=quiz, **qdata)
            for c in choices:
                Choice.objects.create(question=question, **c)


class QuizListSerializer(serializers.ModelSerializer):
    classroom_name = serializers.CharField(source="classroom.name", read_only=True)
    question_count = serializers.IntegerField(read_only=True, default=0)
    my_score = serializers.SerializerMethodField()

    class Meta:
        model = Quiz
        fields = (
            "id",
            "classroom",
            "classroom_name",
            "title",
            "time_limit_minutes",
            "max_score",
            "published",
            "start_at",
            "end_at",
            "question_count",
            "my_score",
        )

    def get_my_score(self, obj):
        request = self.context.get("request")
        if not request or not request.user.is_authenticated:
            return None
        attempt = obj.attempts.filter(student=request.user, submitted_at__isnull=False).first()
        return attempt.score if attempt else None


class AttemptAnswerSerializer(serializers.ModelSerializer):
    class Meta:
        model = AttemptAnswer
        fields = ("question", "choice", "text", "is_correct", "awarded_points")


class QuizAttemptSerializer(serializers.ModelSerializer):
    answers = AttemptAnswerSerializer(many=True, read_only=True)
    remaining_seconds = serializers.IntegerField(read_only=True)

    class Meta:
        model = QuizAttempt
        fields = (
            "id",
            "quiz",
            "started_at",
            "submitted_at",
            "auto_score",
            "score",
            "answers",
            "remaining_seconds",
        )
