from django.shortcuts import render
from .models import restaurant,food
from .serializers import restaurantSerializer,foodSerializer
from rest_framework.viewsets import ModelViewSet
class restaurantViewset(ModelViewSet):
    queryset=restaurant.objects.all()
    serializer_class=restaurantSerializer
    
class foodViewset(ModelViewSet):
    queryset=food.objects.all()
    serializer_class=foodSerializer


