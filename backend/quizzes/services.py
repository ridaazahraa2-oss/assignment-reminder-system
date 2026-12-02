from django.utils import timezone

from .models import AttemptAnswer, Question, QuizAttempt


def remaining_seconds(attempt):
    limit = attempt.quiz.time_limit_minutes * 60
    elapsed = (timezone.now() - attempt.started_at).total_seconds()
    return max(0, int(limit - elapsed))


def grade_attempt(attempt):
    auto = 0
    for answer in attempt.answers.select_related("question", "choice"):
        q = answer.question
        if q.qtype in (Question.Type.MCQ, Question.Type.TRUE_FALSE):
            correct = bool(answer.choice_id and answer.choice and answer.choice.is_correct)
            answer.is_correct = correct
            answer.awarded_points = q.points if correct else 0
            answer.save(update_fields=["is_correct", "awarded_points"])
            auto += answer.awarded_points
        elif answer.awarded_points is None:
            answer.awarded_points = 0
            answer.save(update_fields=["awarded_points"])
    manual = sum(
        a.awarded_points or 0
        for a in attempt.answers.select_related("question")
        if a.question.qtype in (Question.Type.SHORT, Question.Type.ESSAY)
    )
    attempt.auto_score = auto
    attempt.score = auto + manual
    attempt.save(update_fields=["auto_score", "score"])
    return attempt
