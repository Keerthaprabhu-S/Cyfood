from django.shortcuts import render
from .serializers import customerSerializer
from .models import customers
from rest_framework.viewsets import ModelViewSet
class customerViewset(ModelViewSet):    
    queryset=customers.objects.all()
    serializer_class=customerSerializer
    lookup_field = 'phone'

