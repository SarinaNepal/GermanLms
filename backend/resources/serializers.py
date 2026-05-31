from rest_framework import serializers
from .models import Resource


class ResourceSerializer(serializers.ModelSerializer):
    uploaded_by_name = serializers.CharField(source='uploaded_by.full_name', read_only=True)

    class Meta:
        model = Resource
        fields = [
            'id', 'title', 'description', 'resource_type',
            'file_url', 'text_content', 'cefr_level',
            'uploaded_by_name', 'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'file_url', 'uploaded_by_name', 'created_at', 'updated_at']


class ResourceUploadSerializer(serializers.Serializer):
    """Used for actual file uploads — separate from the model serializer"""
    title = serializers.CharField(max_length=255)
    description = serializers.CharField(required=False, allow_blank=True)
    resource_type = serializers.ChoiceField(choices=Resource.ResourceType.choices)
    cefr_level = serializers.CharField(max_length=2, required=False, allow_blank=True)
    file = serializers.FileField(required=False)
    text_content = serializers.CharField(required=False, allow_blank=True)

    def validate(self, data):
        resource_type = data.get('resource_type')
        file = data.get('file')
        text_content = data.get('text_content')

        # File-based types need an actual file
        file_types = ['pdf', 'audio', 'image']
        text_types = ['text', 'vocabulary', 'practice_test']

        if resource_type in file_types and not file:
            raise serializers.ValidationError(f"{resource_type} resources require a file upload.")
        if resource_type in text_types and not text_content:
            raise serializers.ValidationError(f"{resource_type} resources require text content.")

        return data