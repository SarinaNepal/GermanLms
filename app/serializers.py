from rest_framework import serializers
from app.models import Company
class Company_Serializers (serializers.ModelSerializer):
  class Meta():
    model=Company
    fields="__all__"

    # hello0987