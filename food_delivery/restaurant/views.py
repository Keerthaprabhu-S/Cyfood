from django.shortcuts import render
from .models import restaurant
from .serializers import restaurantSerializer
from rest_framework.viewsets import ModelViewSet
class restaurantViewset(ModelViewSet):
    queryset=restaurant.objects.all()
    serializer_class=restaurantSerializer
    lookup_field = 'phone'

