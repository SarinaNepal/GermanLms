import cloudinary.uploader
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes, parser_classes
from rest_framework.parsers import MultiPartParser, FormParser, JSONParser
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response

from account.models import User
from .models import Resource, ResourceAccess
from .serializers import ResourceSerializer, ResourceUploadSerializer, ResourceAccessSerializer
from .utils import upload_to_cloudinary, delete_from_cloudinary


def is_teacher_or_admin(user):
    return user.role in [User.Role.TEACHER, User.Role.ADMIN]

def is_admin(user):
    return user.role == User.Role.ADMIN


# ── List resources ────────────────────────────────────────────────────────────

@api_view(['GET'])
@permission_classes([AllowAny])
def list_resources(request):
    """Anyone can see resource listing — but premium content is locked"""
    resource_type = request.query_params.get('type')
    cefr_level = request.query_params.get('cefr_level')
    search = request.query_params.get('search')

    resources = Resource.objects.select_related('uploaded_by').all()

    if resource_type:
        resources = resources.filter(resource_type=resource_type)
    if cefr_level:
        resources = resources.filter(cefr_level=cefr_level)
    if search:
        resources = resources.filter(title__icontains=search)

    serializer = ResourceSerializer(resources, many=True, context={'request': request})
    return Response(serializer.data)


# ── Resource detail ───────────────────────────────────────────────────────────

@api_view(['GET'])
@permission_classes([AllowAny])
def resource_detail(request, pk):
    try:
        resource = Resource.objects.select_related('uploaded_by').get(pk=pk)
        serializer = ResourceSerializer(resource, context={'request': request})
        return Response(serializer.data)
    except Resource.DoesNotExist:
        return Response({'error': 'Resource not found.'}, status=status.HTTP_404_NOT_FOUND)


# ── Upload resource ───────────────────────────────────────────────────────────

@api_view(['POST'])
@permission_classes([IsAuthenticated])
@parser_classes([MultiPartParser, FormParser, JSONParser])
def upload_resource(request):
    if not is_teacher_or_admin(request.user):
        return Response(
            {'error': 'Only teachers and admins can upload resources.'},
            status=status.HTTP_403_FORBIDDEN
        )

    serializer = ResourceUploadSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    data = serializer.validated_data

    resource_type = data['resource_type']
    file_url = ''
    public_id = ''
    thumbnail_url = ''

    if data.get('file'):
        try:
            # For PDFs — also generate thumbnail (page 1)
            eager = []
            if resource_type == 'pdf':
                eager = [{"page": 1, "width": 400, "crop": "scale", "format": "jpg"}]

            file_url, public_id, thumbnail_url = upload_to_cloudinary(
                data['file'],
                resource_type,
                data['title'],
                eager=eager
            )
        except Exception as e:
            return Response(
                {'error': f'File upload failed: {str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

    # Auto-generate preview_text from text_content if not provided
    preview_text = data.get('preview_text', '')
    if not preview_text and data.get('text_content'):
        preview_text = data['text_content'][:300]

    resource = Resource.objects.create(
        uploaded_by=request.user,
        title=data['title'],
        description=data.get('description', ''),
        resource_type=resource_type,
        file_url=file_url,
        cloudinary_public_id=public_id,
        thumbnail_url=thumbnail_url,
        text_content=data.get('text_content', ''),
        preview_text=preview_text,
        cefr_level=data.get('cefr_level', ''),
        is_premium=data.get('is_premium', False),
        preview_duration=data.get('preview_duration', 30),
    )

    return Response(ResourceSerializer(resource, context={'request': request}).data, status=status.HTTP_201_CREATED)


# ── Delete resource ───────────────────────────────────────────────────────────

@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
def delete_resource(request, pk):
    try:
        resource = Resource.objects.get(pk=pk)
    except Resource.DoesNotExist:
        return Response({'error': 'Resource not found.'}, status=status.HTTP_404_NOT_FOUND)

    if resource.uploaded_by != request.user and not is_admin(request.user):
        return Response({'error': 'Permission denied.'}, status=status.HTTP_403_FORBIDDEN)

    if resource.cloudinary_public_id:
        try:
            delete_from_cloudinary(resource.cloudinary_public_id, resource.resource_type)
        except Exception:
            pass

    resource.delete()
    return Response(status=status.HTTP_204_NO_CONTENT)


# ── Admin — grant access ──────────────────────────────────────────────────────

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def grant_access(request, pk):
    """Admin grants a user access to a premium resource"""
    if not is_admin(request.user):
        return Response({'error': 'Only admins can grant access.'}, status=status.HTTP_403_FORBIDDEN)

    try:
        resource = Resource.objects.get(pk=pk)
    except Resource.DoesNotExist:
        return Response({'error': 'Resource not found.'}, status=status.HTTP_404_NOT_FOUND)

    user_email = request.data.get('email')
    if not user_email:
        return Response({'error': 'Email is required.'}, status=status.HTTP_400_BAD_REQUEST)

    try:
        user = User.objects.get(email=user_email)
    except User.DoesNotExist:
        return Response({'error': 'User not found.'}, status=status.HTTP_404_NOT_FOUND)

    access, created = ResourceAccess.objects.get_or_create(
        user=user,
        resource=resource,
        defaults={'granted_by': request.user}
    )

    if not created:
        return Response({'error': 'User already has access.'}, status=status.HTTP_400_BAD_REQUEST)

    return Response({
        'message': f'Access granted to {user.full_name} for "{resource.title}"'
    })


# ── Admin — revoke access ─────────────────────────────────────────────────────

@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
def revoke_access(request, pk):
    """Admin revokes a user's access to a premium resource"""
    if not is_admin(request.user):
        return Response({'error': 'Only admins can revoke access.'}, status=status.HTTP_403_FORBIDDEN)

    try:
        resource = Resource.objects.get(pk=pk)
    except Resource.DoesNotExist:
        return Response({'error': 'Resource not found.'}, status=status.HTTP_404_NOT_FOUND)

    user_email = request.data.get('email')
    try:
        user = User.objects.get(email=user_email)
        ResourceAccess.objects.filter(user=user, resource=resource).delete()
        return Response({'message': f'Access revoked for {user.full_name}'})
    except User.DoesNotExist:
        return Response({'error': 'User not found.'}, status=status.HTTP_404_NOT_FOUND)


# ── List accesses for a resource ──────────────────────────────────────────────

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def resource_accesses(request, pk):
    """Admin sees who has access to a resource"""
    if not is_admin(request.user):
        return Response({'error': 'Only admins can view access list.'}, status=status.HTTP_403_FORBIDDEN)

    try:
        resource = Resource.objects.get(pk=pk)
    except Resource.DoesNotExist:
        return Response({'error': 'Resource not found.'}, status=status.HTTP_404_NOT_FOUND)

    accesses = ResourceAccess.objects.filter(resource=resource).select_related('user', 'granted_by')
    return Response(ResourceAccessSerializer(accesses, many=True).data)