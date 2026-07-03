from django.utils import timezone
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response

from account.models import User
from core.permission import IsAdmin, IsTeacherOrAdmin
from .models import (
    MockExam, ExamSection, ExamQuestion,
    QuestionOption, ExamAttempt, AttemptAnswer
)
from .serializers import (
    MockExamListSerializer, MockExamDetailSerializer,
    MockExamAdminSerializer, ExamSectionAdminSerializer,
    ExamQuestionAdminSerializer, SubmitExamSerializer,
    ExamAttemptSerializer, ExamAttemptDetailSerializer
)


# ── Public exam listing ───────────────────────────────────────────────────────

@api_view(['GET'])
@permission_classes([AllowAny])
def exam_list(request):
    """Public — list all published exams"""
    exams = MockExam.objects.filter(
        is_published=True
    ).prefetch_related('sections__questions').select_related('created_by')

    cefr = request.query_params.get('cefr_level')
    exam_type = request.query_params.get('exam_type')

    if cefr:
        exams = exams.filter(cefr_level=cefr)
    if exam_type:
        exams = exams.filter(exam_type=exam_type)

    return Response(MockExamListSerializer(exams, many=True).data)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def exam_detail(request, pk):
    """Authenticated — get full exam with questions (no correct answers)"""
    try:
        exam = MockExam.objects.filter(
            is_published=True
        ).prefetch_related(
            'sections__questions__options'
        ).get(pk=pk)
    except MockExam.DoesNotExist:
        return Response({'error': 'Exam not found.'}, status=status.HTTP_404_NOT_FOUND)

    return Response(MockExamDetailSerializer(exam).data)


# ── Exam attempts ─────────────────────────────────────────────────────────────

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def start_exam(request, pk):
    """Student starts an exam attempt"""
    if request.user.role != 'student':
        return Response({'error': 'Only students can take exams.'}, status=status.HTTP_403_FORBIDDEN)

    try:
        exam = MockExam.objects.prefetch_related(
            'sections__questions'
        ).get(pk=pk, is_published=True)
    except MockExam.DoesNotExist:
        return Response({'error': 'Exam not found.'}, status=status.HTTP_404_NOT_FOUND)

    # Check if already has in-progress attempt
    existing = ExamAttempt.objects.filter(
        student=request.user,
        exam=exam,
        status=ExamAttempt.Status.IN_PROGRESS
    ).first()

    if existing:
        return Response({
            'attempt_id': str(existing.id),
            'message': 'Resuming existing attempt.',
            'exam': MockExamDetailSerializer(exam).data
        })

    # Calculate max score
    max_score = sum(
        q.points
        for section in exam.sections.all()
        for q in section.questions.all()
    )

    attempt = ExamAttempt.objects.create(
        student=request.user,
        exam=exam,
        max_score=max_score,
    )

    return Response({
        'attempt_id': str(attempt.id),
        'message': 'Exam started.',
        'exam': MockExamDetailSerializer(exam).data
    }, status=status.HTTP_201_CREATED)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def submit_exam(request, attempt_id):
    """Student submits exam answers"""
    try:
        attempt = ExamAttempt.objects.select_related('exam').get(
            pk=attempt_id,
            student=request.user,
            status=ExamAttempt.Status.IN_PROGRESS
        )
    except ExamAttempt.DoesNotExist:
        return Response({'error': 'Attempt not found.'}, status=status.HTTP_404_NOT_FOUND)

    serializer = SubmitExamSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)

    answers_data = serializer.validated_data['answers']
    auto_score = 0
    has_essay = False

    for answer_data in answers_data:
        try:
            question = ExamQuestion.objects.get(pk=answer_data['question_id'])
        except ExamQuestion.DoesNotExist:
            continue

        answer_obj, _ = AttemptAnswer.objects.get_or_create(
            attempt=attempt,
            question=question
        )

        if question.question_type == 'mcq' or question.question_type == 'true_false':
            # Auto-grade MCQ and True/False
            if answer_data.get('selected_option_id'):
                try:
                    option = QuestionOption.objects.get(
                        pk=answer_data['selected_option_id'],
                        question=question
                    )
                    answer_obj.selected_option = option
                    answer_obj.is_correct = option.is_correct
                    if option.is_correct:
                        answer_obj.score = question.points
                        auto_score += question.points
                    else:
                        answer_obj.score = 0
                except QuestionOption.DoesNotExist:
                    pass

        elif question.question_type == 'fill_blank':
            # Auto-grade fill in the blank (case-insensitive)
            text = answer_data.get('text_answer', '').strip().lower()
            correct = question.correct_answer.strip().lower()
            answer_obj.text_answer = answer_data.get('text_answer', '')
            answer_obj.is_correct = text == correct
            if answer_obj.is_correct:
                answer_obj.score = question.points
                auto_score += question.points

        elif question.question_type == 'essay':
            # Essay — save answer, mark for manual grading
            answer_obj.text_answer = answer_data.get('text_answer', '')
            answer_obj.is_correct = None  # needs manual grading
            has_essay = True

        answer_obj.save()

    # Update attempt
    attempt.auto_score = auto_score
    attempt.total_score = auto_score  # manual score added later
    attempt.status = ExamAttempt.Status.SUBMITTED if has_essay else ExamAttempt.Status.GRADED
    attempt.submitted_at = timezone.now()
    attempt.save()

    return Response(ExamAttemptDetailSerializer(attempt).data)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def attempt_result(request, attempt_id):
    """Get full attempt result with answers"""
    try:
        attempt = ExamAttempt.objects.prefetch_related(
            'answers__question__options',
            'answers__selected_option'
        ).get(pk=attempt_id, student=request.user)
    except ExamAttempt.DoesNotExist:
        return Response({'error': 'Attempt not found.'}, status=status.HTTP_404_NOT_FOUND)

    if attempt.status == ExamAttempt.Status.IN_PROGRESS:
        return Response({'error': 'Exam not submitted yet.'}, status=status.HTTP_400_BAD_REQUEST)

    return Response(ExamAttemptDetailSerializer(attempt).data)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def my_attempts(request):
    """Student's exam history"""
    attempts = ExamAttempt.objects.filter(
        student=request.user
    ).select_related('exam').order_by('-started_at')

    return Response(ExamAttemptSerializer(attempts, many=True).data)


# ── Admin/Teacher — manage exams ──────────────────────────────────────────────

@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
def manage_exams(request):
    """Admin/Teacher creates and lists all exams"""
    if request.user.role not in ['admin', 'teacher']:
        return Response({'error': 'Permission denied.'}, status=status.HTTP_403_FORBIDDEN)

    if request.method == 'GET':
        exams = MockExam.objects.filter(
            created_by=request.user
        ).prefetch_related('sections__questions')
        return Response(MockExamAdminSerializer(exams, many=True).data)

    # POST — create exam
    serializer = MockExamListSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    exam = serializer.save(created_by=request.user)
    return Response(MockExamAdminSerializer(exam).data, status=status.HTTP_201_CREATED)


@api_view(['GET', 'PATCH', 'DELETE'])
@permission_classes([IsAuthenticated])
def manage_exam_detail(request, pk):
    """Admin/Teacher manages single exam"""
    try:
        exam = MockExam.objects.get(pk=pk, created_by=request.user)
    except MockExam.DoesNotExist:
        return Response({'error': 'Exam not found.'}, status=status.HTTP_404_NOT_FOUND)

    if request.method == 'GET':
        return Response(MockExamAdminSerializer(exam).data)

    if request.method == 'PATCH':
        serializer = MockExamListSerializer(exam, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(MockExamAdminSerializer(exam).data)

    if request.method == 'DELETE':
        exam.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def add_section(request, exam_pk):
    """Add section to exam"""
    try:
        exam = MockExam.objects.get(pk=exam_pk, created_by=request.user)
    except MockExam.DoesNotExist:
        return Response({'error': 'Exam not found.'}, status=status.HTTP_404_NOT_FOUND)

    serializer = ExamSectionAdminSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    section = serializer.save(exam=exam)
    return Response(ExamSectionAdminSerializer(section).data, status=status.HTTP_201_CREATED)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def add_question(request, section_pk):
    """Add question to section"""
    try:
        section = ExamSection.objects.select_related('exam').get(
            pk=section_pk,
            exam__created_by=request.user
        )
    except ExamSection.DoesNotExist:
        return Response({'error': 'Section not found.'}, status=status.HTTP_404_NOT_FOUND)

    data = request.data.copy()
    options_data = data.pop('options', [])

    serializer = ExamQuestionAdminSerializer(data=data)
    serializer.is_valid(raise_exception=True)
    question = serializer.save(section=section)

    # Create options for MCQ/TF
    for opt in options_data:
        QuestionOption.objects.create(
            question=question,
            option_text=opt.get('option_text', ''),
            is_correct=opt.get('is_correct', False),
            order=opt.get('order', 1)
        )

    return Response(ExamQuestionAdminSerializer(question).data, status=status.HTTP_201_CREATED)


@api_view(['PATCH'])
@permission_classes([IsAuthenticated])
def grade_essay(request, attempt_id, question_id):
    """Teacher manually grades essay answer"""
    if request.user.role not in ['admin', 'teacher']:
        return Response({'error': 'Permission denied.'}, status=status.HTTP_403_FORBIDDEN)

    try:
        answer = AttemptAnswer.objects.select_related('attempt').get(
            attempt__id=attempt_id,
            question__id=question_id
        )
    except AttemptAnswer.DoesNotExist:
        return Response({'error': 'Answer not found.'}, status=status.HTTP_404_NOT_FOUND)

    score = request.data.get('score', 0)
    answer.score = score
    answer.save()

    # Update attempt total score
    attempt = answer.attempt
    manual_score = sum(
        a.score for a in attempt.answers.filter(
            question__question_type='essay'
        )
    )
    attempt.manual_score = manual_score
    attempt.total_score = attempt.auto_score + manual_score
    attempt.status = ExamAttempt.Status.GRADED
    attempt.save()

    return Response({'message': 'Essay graded.', 'score': score})