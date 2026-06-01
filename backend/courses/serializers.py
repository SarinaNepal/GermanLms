from rest_framework import serializers
from .models import Course, Lesson, Enrollment, Certificate
from resources.serializers import ResourceSerializer


class LessonSerializer(serializers.ModelSerializer):
    resources = ResourceSerializer(many=True, read_only=True)
    resource_ids = serializers.ListField(
        child=serializers.UUIDField(),
        write_only=True,
        required=False
    )

    class Meta:
        model = Lesson
        fields = [
            'id', 'title', 'description', 'order',
            'video_url', 'text_content',
            'resources', 'resource_ids',
            'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

    def create(self, validated_data):
        resource_ids = validated_data.pop('resource_ids', [])
        lesson = Lesson.objects.create(**validated_data)
        if resource_ids:
            lesson.resources.set(resource_ids)
        return lesson

    def update(self, instance, validated_data):
        resource_ids = validated_data.pop('resource_ids', None)
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        if resource_ids is not None:
            instance.resources.set(resource_ids)
        return instance


class CourseSerializer(serializers.ModelSerializer):
    teacher_name = serializers.CharField(source='teacher.full_name', read_only=True)
    lesson_count = serializers.SerializerMethodField()
    enrollment_count = serializers.SerializerMethodField()

    class Meta:
        model = Course
        fields = [
            'id', 'title', 'description', 'cefr_level',
            'price', 'thumbnail_url', 'status',
            'teacher_name', 'lesson_count', 'enrollment_count',
            'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'teacher_name', 'created_at', 'updated_at']

    def get_lesson_count(self, obj):
        return obj.lessons.count()

    def get_enrollment_count(self, obj):
        return obj.enrollments.count()


class CourseDetailSerializer(CourseSerializer):
    """Full course with lessons — used for course detail page"""
    lessons = LessonSerializer(many=True, read_only=True)

    class Meta(CourseSerializer.Meta):
        fields = CourseSerializer.Meta.fields + ['lessons']


class EnrollmentSerializer(serializers.ModelSerializer):
    course = CourseSerializer(read_only=True)
    student_name = serializers.CharField(source='student.full_name', read_only=True)

    class Meta:
        model = Enrollment
        fields = [
            'id', 'course', 'student_name',
            'status', 'enrolled_at', 'completed_at',
        ]
        read_only_fields = fields


class CertificateSerializer(serializers.ModelSerializer):
    course_title = serializers.CharField(source='course.title', read_only=True)
    student_name = serializers.CharField(source='student.full_name', read_only=True)
    cefr_level = serializers.CharField(source='course.cefr_level', read_only=True)

    class Meta:
        model = Certificate
        fields = [
            'id', 'course_title', 'student_name',
            'cefr_level', 'issued_at',
        ]
        read_only_fields = fields