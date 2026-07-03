from django.db import models

# Create your models here.
import uuid
from django.db import models
from account.models import User


class MockExam(models.Model):

    class ExamType(models.TextChoices):
        GOETHE = 'goethe', 'Goethe-Zertifikat'
        TESTDAF = 'testdaf', 'TestDaF'
        TELC = 'telc', 'telc Deutsch'
        OSD = 'osd', 'ÖSD'
        CUSTOM = 'custom', 'Custom'

    class CEFRLevel(models.TextChoices):
        A1 = 'A1', 'A1'
        A2 = 'A2', 'A2'
        B1 = 'B1', 'B1'
        B2 = 'B2', 'B2'
        C1 = 'C1', 'C1'
        C2 = 'C2', 'C2'

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='created_exams')

    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    exam_type = models.CharField(max_length=10, choices=ExamType.choices, default=ExamType.CUSTOM)
    cefr_level = models.CharField(max_length=2, choices=CEFRLevel.choices)

    # Time limit in minutes (0 = no limit)
    time_limit = models.PositiveIntegerField(default=0)
    is_published = models.BooleanField(default=False)
    passing_score = models.PositiveIntegerField(default=60)  # percentage

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'mock_exams'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.title} ({self.cefr_level})"


class ExamSection(models.Model):

    class SectionType(models.TextChoices):
        READING = 'reading', 'Reading (Lesen)'
        LISTENING = 'listening', 'Listening (Hören)'
        WRITING = 'writing', 'Writing (Schreiben)'
        GRAMMAR = 'grammar', 'Grammar (Grammatik)'
        SPEAKING = 'speaking', 'Speaking (Sprechen)'

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    exam = models.ForeignKey(MockExam, on_delete=models.CASCADE, related_name='sections')

    title = models.CharField(max_length=255)
    section_type = models.CharField(max_length=10, choices=SectionType.choices)
    instructions = models.TextField(blank=True)

    # For listening — audio file URL
    audio_url = models.URLField(blank=True)

    # For reading — passage text
    passage = models.TextField(blank=True)

    order = models.PositiveIntegerField(default=1)

    class Meta:
        db_table = 'exam_sections'
        ordering = ['order']

    def __str__(self):
        return f"{self.exam.title} — {self.title}"


class ExamQuestion(models.Model):

    class QuestionType(models.TextChoices):
        MCQ = 'mcq', 'Multiple Choice'
        TRUE_FALSE = 'true_false', 'True / False'
        FILL_BLANK = 'fill_blank', 'Fill in the Blank'
        ESSAY = 'essay', 'Essay / Open Answer'

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    section = models.ForeignKey(ExamSection, on_delete=models.CASCADE, related_name='questions')

    question_text = models.TextField()
    question_type = models.CharField(max_length=10, choices=QuestionType.choices)

    # Points for this question
    points = models.PositiveIntegerField(default=1)
    order = models.PositiveIntegerField(default=1)

    # For fill_blank and essay — correct answer or model answer
    correct_answer = models.TextField(blank=True)

    # Explanation shown after answering
    explanation = models.TextField(blank=True)

    class Meta:
        db_table = 'exam_questions'
        ordering = ['order']

    def __str__(self):
        return f"Q{self.order}: {self.question_text[:50]}"


class QuestionOption(models.Model):
    """Options for MCQ and True/False questions"""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    question = models.ForeignKey(ExamQuestion, on_delete=models.CASCADE, related_name='options')

    option_text = models.CharField(max_length=500)
    is_correct = models.BooleanField(default=False)
    order = models.PositiveIntegerField(default=1)

    class Meta:
        db_table = 'question_options'
        ordering = ['order']

    def __str__(self):
        return f"{self.option_text} ({'correct' if self.is_correct else 'wrong'})"


class ExamAttempt(models.Model):

    class Status(models.TextChoices):
        IN_PROGRESS = 'in_progress', 'In Progress'
        SUBMITTED = 'submitted', 'Submitted'
        GRADED = 'graded', 'Graded'

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    student = models.ForeignKey(User, on_delete=models.CASCADE, related_name='exam_attempts')
    exam = models.ForeignKey(MockExam, on_delete=models.CASCADE, related_name='attempts')

    status = models.CharField(max_length=15, choices=Status.choices, default=Status.IN_PROGRESS)

    # Auto-graded score (MCQ/TF/Fill)
    auto_score = models.DecimalField(max_digits=5, decimal_places=2, default=0)

    # Manual score added by teacher for essay questions
    manual_score = models.DecimalField(max_digits=5, decimal_places=2, default=0)

    # Total score = auto + manual
    total_score = models.DecimalField(max_digits=5, decimal_places=2, default=0)

    # Max possible score
    max_score = models.DecimalField(max_digits=5, decimal_places=2, default=0)

    started_at = models.DateTimeField(auto_now_add=True)
    submitted_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = 'exam_attempts'
        ordering = ['-started_at']

    def __str__(self):
        return f"{self.student.full_name} — {self.exam.title}"

    @property
    def percentage(self):
        if self.max_score == 0:
            return 0
        return round((self.total_score / self.max_score) * 100, 1)

    @property
    def passed(self):
        return self.percentage >= self.exam.passing_score


class AttemptAnswer(models.Model):
    """Student's answer for each question"""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    attempt = models.ForeignKey(ExamAttempt, on_delete=models.CASCADE, related_name='answers')
    question = models.ForeignKey(ExamQuestion, on_delete=models.CASCADE, related_name='answers')

    # For MCQ/TF — selected option
    selected_option = models.ForeignKey(
        QuestionOption,
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='selected_answers'
    )

    # For fill_blank and essay — text answer
    text_answer = models.TextField(blank=True)

    # Auto-graded score for this answer
    score = models.DecimalField(max_digits=5, decimal_places=2, default=0)

    # Is this answer correct (for auto-graded)
    is_correct = models.BooleanField(null=True, blank=True)

    class Meta:
        db_table = 'attempt_answers'
        unique_together = ['attempt', 'question']

    def __str__(self):
        return f"Answer: {self.question.question_text[:30]}"