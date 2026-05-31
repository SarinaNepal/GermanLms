from django.shortcuts import render

# Create your views here.
import cloudinary.uploader
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes, parser_classes
from rest_framework.parsers import MultiPartParser, FormParser, JSONParser
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response

from account.models import User
from .models import Resource
from .serializers import ResourceSerializer, ResourceUploadSerializer
from .utils import upload_to_cloudinary, delete_from_cloudinary


def is_teacher_or_admin(user):
    return user.role in [User.Role.TEACHER, User.Role.ADMIN]


# ── Upload a resource ─────────────────────────────────────────────────────────

@api_view(['POST'])
@permission_classes([IsAuthenticated])
@parser_classes([MultiPartParser, FormParser, JSONParser])
def upload_resource(request):
    """Teachers and admins can upload resources"""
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

    # Upload file to Cloudinary if file-based resource
    if data.get('file'):
        try:
            file_url, public_id = upload_to_cloudinary(
                data['file'],
                resource_type,
                data['title']
            )
        except Exception as e:
            return Response(
                {'error': f'File upload failed: {str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

    # Save resource to DB
    resource = Resource.objects.create(
        uploaded_by=request.user,
        title=data['title'],
        description=data.get('description', ''),
        resource_type=resource_type,
        file_url=file_url,
        cloudinary_public_id=public_id,
        text_content=data.get('text_content', ''),
        cefr_level=data.get('cefr_level', ''),
    )

    return Response(ResourceSerializer(resource).data, status=status.HTTP_201_CREATED)


# ── List resources ────────────────────────────────────────────────────────────

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def list_resources(request):
    """Authenticated users can browse resources"""
    resource_type = request.query_params.get('type')
    cefr_level = request.query_params.get('cefr_level')

    resources = Resource.objects.select_related('uploaded_by').all()

    if resource_type:
        resources = resources.filter(resource_type=resource_type)
    if cefr_level:
        resources = resources.filter(cefr_level=cefr_level)

    return Response(ResourceSerializer(resources, many=True).data)


# ── Get single resource ───────────────────────────────────────────────────────

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def resource_detail(request, pk):
    try:
        resource = Resource.objects.select_related('uploaded_by').get(pk=pk)
        return Response(ResourceSerializer(resource).data)
    except Resource.DoesNotExist:
        return Response({'error': 'Resource not found.'}, status=status.HTTP_404_NOT_FOUND)


# ── Delete resource ───────────────────────────────────────────────────────────

@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
def delete_resource(request, pk):
    try:
        resource = Resource.objects.get(pk=pk)
    except Resource.DoesNotExist:
        return Response({'error': 'Resource not found.'}, status=status.HTTP_404_NOT_FOUND)

    # Only uploader or admin can delete
    if resource.uploaded_by != request.user and request.user.role != User.Role.ADMIN:
        return Response({'error': 'Permission denied.'}, status=status.HTTP_403_FORBIDDEN)

    # Delete from Cloudinary if file exists
    if resource.cloudinary_public_id:
        try:
            delete_from_cloudinary(resource.cloudinary_public_id, resource.resource_type)
        except Exception:
            pass  # log this in production

    resource.delete()
    return Response(status=status.HTTP_204_NO_CONTENT)