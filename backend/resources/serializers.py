from rest_framework import serializers
from .models import Resource, ResourceAccess


class ResourceSerializer(serializers.ModelSerializer):
    uploaded_by_name = serializers.CharField(source='uploaded_by.full_name', read_only=True)
    has_access = serializers.SerializerMethodField()
    content = serializers.SerializerMethodField()
    thumbnail = serializers.SerializerMethodField()

    class Meta:
        model = Resource
        fields = [
            'id', 'title', 'description', 'resource_type',
            'file_url', 'thumbnail_url', 'thumbnail',
            'text_content', 'preview_text', 'content',
            'cefr_level', 'is_premium', 'preview_duration',
            'uploaded_by_name', 'has_access',
            'created_at', 'updated_at',
        ]
        read_only_fields = [
            'id', 'uploaded_by_name', 'has_access',
            'content', 'thumbnail', 'created_at', 'updated_at'
        ]

    def get_has_access(self, obj):
        """Check if current user has access to this resource"""
        request = self.context.get('request')
        if not request or not request.user.is_authenticated:
            return False
        if not obj.is_premium:
            return True  # free resource — everyone has access
        if request.user.role in ['admin']:
            return True  # admin always has access
        if obj.uploaded_by == request.user:
            return True  # uploader always has access
        return ResourceAccess.objects.filter(
            user=request.user,
            resource=obj
        ).exists()

    def get_content(self, obj):
        """Return full content or preview based on access"""
        request = self.context.get('request')
        has_access = self.get_has_access(obj)

        if has_access:
            return {
                'type': 'full',
                'text': obj.text_content,
                'file_url': obj.file_url,
            }
        else:
            # Return preview only
            preview = obj.preview_text or (obj.text_content[:300] + '...' if obj.text_content else '')
            return {
                'type': 'preview',
                'text': preview,
                'file_url': None,  # hide file URL for premium
                'preview_duration': obj.preview_duration,
            }

    def get_thumbnail(self, obj):
        """Generate thumbnail URL from Cloudinary for PDFs"""
        if obj.thumbnail_url:
            return obj.thumbnail_url
        # Auto-generate PDF thumbnail from Cloudinary
        if obj.resource_type == 'pdf' and obj.cloudinary_public_id:
            # Cloudinary converts PDF page 1 to image automatically
            cloud_name = obj.file_url.split('/')[5] if obj.file_url else ''
            if cloud_name:
                return f"https://res.cloudinary.com/{cloud_name}/image/upload/pg_1,w_400,f_jpg/{obj.cloudinary_public_id}"
        return None


class ResourceUploadSerializer(serializers.Serializer):
    """Used for actual file uploads"""
    title = serializers.CharField(max_length=255)
    description = serializers.CharField(required=False, allow_blank=True)
    resource_type = serializers.ChoiceField(choices=Resource.ResourceType.choices)
    cefr_level = serializers.CharField(max_length=2, required=False, allow_blank=True)
    file = serializers.FileField(required=False)
    text_content = serializers.CharField(required=False, allow_blank=True)
    preview_text = serializers.CharField(required=False, allow_blank=True)
    is_premium = serializers.BooleanField(default=False)
    preview_duration = serializers.IntegerField(default=30, required=False)

    def validate(self, data):
        resource_type = data.get('resource_type')
        file = data.get('file')
        text_content = data.get('text_content')

        file_types = ['pdf', 'audio', 'image']
        text_types = ['text', 'vocabulary', 'practice_test']

        if resource_type in file_types and not file:
            raise serializers.ValidationError(f"{resource_type} resources require a file upload.")
        if resource_type in text_types and not text_content:
            raise serializers.ValidationError(f"{resource_type} resources require text content.")

        return data


class ResourceAccessSerializer(serializers.ModelSerializer):
    user_email = serializers.EmailField(source='user.email', read_only=True)
    user_name = serializers.CharField(source='user.full_name', read_only=True)
    resource_title = serializers.CharField(source='resource.title', read_only=True)

    class Meta:
        model = ResourceAccess
        fields = ['id', 'user_email', 'user_name', 'resource_title', 'granted_at']
        read_only_fields = fields