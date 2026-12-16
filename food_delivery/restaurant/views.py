from .models import restaurant,food
from django.shortcuts import get_object_or_404
from .serializers import restaurantSerializer,foodSerializer
from rest_framework.viewsets import ModelViewSet
from login.permissions import Isrestaurant
from .permissions import IsrestaurantOwner,IsFoodOwner
class restaurantViewset(ModelViewSet):
    queryset=restaurant.objects.all()
    serializer_class=restaurantSerializer
    def get_permissions(self):
            if self.action in ['list','retrieve']:
                return super().get_permissions()
            return [Isrestaurant(),IsrestaurantOwner()]
    lookup_field = 'res_login__username'
    lookup_url_kwarg = 'username'
    def perform_create(self, serializer):
        serializer.save(res_login=self.request.user)
    
    
class foodViewset(ModelViewSet):
    queryset=food.objects.all()
    serializer_class=foodSerializer
    def get_permissions(self):
                if self.action in ['list','retrieve']:
                    return super().get_permissions()
                return [Isrestaurant(),IsFoodOwner()]
    def perform_create(self, serializer):
        restaurant_obj = get_object_or_404(
            restaurant, res_login=self.request.user
        )

        serializer.save(restaurant=restaurant_obj)
    
   

