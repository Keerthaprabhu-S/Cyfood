from django.shortcuts import render
from .models import delivery_person
from .serializers import deliverySerializer
from rest_framework.viewsets import ModelViewSet
class deliveryViewset(ModelViewSet):
  queryset=delivery_person.objects.all()
  serializer_class=deliverySerializer
  lookup_field = 'phone'
