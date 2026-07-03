from rest_framework import serializers
from .models import (
    MockExam, ExamSection, ExamQuestion,
    QuestionOption, ExamAttempt, AttemptAnswer
)


class QuestionOptionSerializer(serializers.ModelSerializer):
    class Meta:
        model = QuestionOption
        fields = ['id', 'option_text', 'order']
        # NOTE: is_correct is NOT included here
        # We never send correct answer to student during exam


class QuestionOptionAdminSerializer(serializers.ModelSerializer):
    """Full serializer for admin/teacher — includes is_correct"""
    class Meta:
        model = QuestionOption
        fields = ['id', 'option_text', 'is_correct', 'order']


class ExamQuestionSerializer(serializers.ModelSerializer):
    """For students taking exam — hides correct answers"""
    options = QuestionOptionSerializer(many=True, read_only=True)

    class Meta:
        model = ExamQuestion
        fields = [
            'id', 'question_text', 'question_type',
            'points', 'order', 'options'
            # correct_answer and explanation hidden during exam
        ]


class ExamQuestionResultSerializer(serializers.ModelSerializer):
    """After submission — shows correct answer and explanation"""
    options = QuestionOptionAdminSerializer(many=True, read_only=True)

    class Meta:
        model = ExamQuestion
        fields = [
            'id', 'question_text', 'question_type',
            'points', 'order', 'options',
            'correct_answer', 'explanation'
        ]


class ExamQuestionAdminSerializer(serializers.ModelSerializer):
    """For admin/teacher creating questions"""
    options = QuestionOptionAdminSerializer(many=True, read_only=True)

    class Meta:
        model = ExamQuestion
        fields = [
            'id', 'question_text', 'question_type',
            'points', 'order', 'options',
            'correct_answer', 'explanation'
        ]
        read_only_fields = ['id']


class ExamSectionSerializer(serializers.ModelSerializer):
    questions = ExamQuestionSerializer(many=True, read_only=True)
    question_count = serializers.SerializerMethodField()

    class Meta:
        model = ExamSection
        fields = [
            'id', 'title', 'section_type', 'instructions',
            'audio_url', 'passage', 'order',
            'questions', 'question_count'
        ]
        read_only_fields = ['id']

    def get_question_count(self, obj):
        return obj.questions.count()


class ExamSectionAdminSerializer(serializers.ModelSerializer):
    questions = ExamQuestionAdminSerializer(many=True, read_only=True)

    class Meta:
        model = ExamSection
        fields = [
            'id', 'title', 'section_type', 'instructions',
            'audio_url', 'passage', 'order', 'questions'
        ]
        read_only_fields = ['id']


class MockExamListSerializer(serializers.ModelSerializer):
    """Lightweight — for listing exams"""
    created_by_name = serializers.CharField(source='created_by.full_name', read_only=True)
    section_count = serializers.SerializerMethodField()
    question_count = serializers.SerializerMethodField()
    attempt_count = serializers.SerializerMethodField()

    class Meta:
        model = MockExam
        fields = [
            'id', 'title', 'description', 'exam_type',
            'cefr_level', 'time_limit', 'passing_score',
            'is_published', 'created_by_name',
            'section_count', 'question_count', 'attempt_count',
            'created_at'
        ]

    def get_section_count(self, obj):
        return obj.sections.count()

    def get_question_count(self, obj):
        return sum(s.questions.count() for s in obj.sections.all())

    def get_attempt_count(self, obj):
        return obj.attempts.count()


class MockExamDetailSerializer(MockExamListSerializer):
    """Full exam with sections and questions — for students"""
    sections = ExamSectionSerializer(many=True, read_only=True)

    class Meta(MockExamListSerializer.Meta):
        fields = MockExamListSerializer.Meta.fields + ['sections']


class MockExamAdminSerializer(MockExamListSerializer):
    """Full exam for admin — includes correct answers"""
    sections = ExamSectionAdminSerializer(many=True, read_only=True)

    class Meta(MockExamListSerializer.Meta):
        fields = MockExamListSerializer.Meta.fields + ['sections']


class AttemptAnswerSerializer(serializers.Serializer):
    """For submitting answers"""
    question_id = serializers.UUIDField()
    selected_option_id = serializers.UUIDField(required=False, allow_null=True)
    text_answer = serializers.CharField(required=False, allow_blank=True)


class SubmitExamSerializer(serializers.Serializer):
    answers = AttemptAnswerSerializer(many=True)


class AttemptAnswerResultSerializer(serializers.ModelSerializer):
    question = ExamQuestionResultSerializer(read_only=True)
    selected_option = QuestionOptionAdminSerializer(read_only=True)

    class Meta:
        model = AttemptAnswer
        fields = [
            'id', 'question', 'selected_option',
            'text_answer', 'score', 'is_correct'
        ]


class ExamAttemptSerializer(serializers.ModelSerializer):
    exam_title = serializers.CharField(source='exam.title', read_only=True)
    exam_level = serializers.CharField(source='exam.cefr_level', read_only=True)
    percentage = serializers.FloatField(read_only=True)
    passed = serializers.BooleanField(read_only=True)

    class Meta:
        model = ExamAttempt
        fields = [
            'id', 'exam_title', 'exam_level',
            'status', 'auto_score', 'manual_score',
            'total_score', 'max_score', 'percentage', 'passed',
            'started_at', 'submitted_at'
        ]
        read_only_fields = fields


class ExamAttemptDetailSerializer(ExamAttemptSerializer):
    """Full attempt with all answers and results"""
    answers = AttemptAnswerResultSerializer(many=True, read_only=True)

    class Meta(ExamAttemptSerializer.Meta):
        fields = ExamAttemptSerializer.Meta.fields + ['answers']