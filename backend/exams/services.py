from decimal import Decimal
from django.utils import timezone
from .models import (
    ExamAttempt, AttemptAnswer, ExamQuestion,
    QuestionOption, MockExam
)


def grade_attempt(attempt: ExamAttempt, answers_data: list) -> ExamAttempt:
    """
    Core grading logic.
    - MCQ / True-False  → check selected_option.is_correct
    - Fill in blank     → case-insensitive string match
    - Essay             → score = 0, flagged for manual grading
    Returns the updated attempt.
    """
    auto_score = Decimal('0')
    max_score = Decimal('0')

    for answer_data in answers_data:
        question_id = answer_data.get('question_id')
        selected_option_id = answer_data.get('selected_option_id')
        text_answer = answer_data.get('text_answer', '').strip()

        try:
            question = ExamQuestion.objects.get(id=question_id, section__exam=attempt.exam)
        except ExamQuestion.DoesNotExist:
            continue

        max_score += Decimal(str(question.points))

        # Get or create the answer record
        answer, _ = AttemptAnswer.objects.get_or_create(
            attempt=attempt,
            question=question
        )
        answer.text_answer = text_answer
        answer.score = Decimal('0')
        answer.is_correct = None

        # ── MCQ / True-False ─────────────────────────────────────────
        if question.question_type in (
            ExamQuestion.QuestionType.MCQ,
            ExamQuestion.QuestionType.TRUE_FALSE
        ):
            if selected_option_id:
                try:
                    option = QuestionOption.objects.get(
                        id=selected_option_id,
                        question=question
                    )
                    answer.selected_option = option
                    if option.is_correct:
                        answer.score = Decimal(str(question.points))
                        answer.is_correct = True
                        auto_score += answer.score
                    else:
                        answer.is_correct = False
                except QuestionOption.DoesNotExist:
                    answer.is_correct = False
            else:
                answer.is_correct = False

        # ── Fill in the Blank ─────────────────────────────────────────
        elif question.question_type == ExamQuestion.QuestionType.FILL_BLANK:
            correct = question.correct_answer.strip().lower()
            if text_answer.lower() == correct:
                answer.score = Decimal(str(question.points))
                answer.is_correct = True
                auto_score += answer.score
            else:
                answer.is_correct = False

        # ── Essay — manual grading, score stays 0 ────────────────────
        elif question.question_type == ExamQuestion.QuestionType.ESSAY:
            answer.is_correct = None   # undecided until teacher grades

        answer.save()

    # Update attempt totals
    attempt.auto_score = auto_score
    attempt.max_score = max_score
    attempt.total_score = auto_score   # manual_score added later by teacher
    attempt.status = ExamAttempt.Status.SUBMITTED
    attempt.submitted_at = timezone.now()
    attempt.save()

    return attempt


def apply_manual_score(attempt: ExamAttempt, question_scores: list) -> ExamAttempt:
    """
    Teacher grades essay questions.
    question_scores: [{'answer_id': uuid, 'score': float}, ...]
    """
    manual_score = Decimal('0')

    for item in question_scores:
        try:
            answer = AttemptAnswer.objects.get(
                id=item['answer_id'],
                attempt=attempt,
                question__question_type=ExamQuestion.QuestionType.ESSAY
            )
            awarded = Decimal(str(item['score']))
            max_points = Decimal(str(answer.question.points))

            # Clamp to max points for that question
            answer.score = min(awarded, max_points)
            answer.is_correct = answer.score > 0
            answer.save()
            manual_score += answer.score
        except AttemptAnswer.DoesNotExist:
            continue

    attempt.manual_score = manual_score
    attempt.total_score = attempt.auto_score + manual_score
    attempt.status = ExamAttempt.Status.GRADED
    attempt.save()

    return attempt