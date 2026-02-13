from django.shortcuts import render
from rest_framework import viewsets
from app.models import Company
from app.serializers import Company_Serializers
# Create your views here.
class company_Views(viewsets.ModelViewSet):
  queryset=Company.objects.all()
  serializer_class=Company_Serializers