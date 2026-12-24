from .models import restaurant,food
from django.shortcuts import get_object_or_404
from .serializers import restaurantSerializer,foodSerializer
from rest_framework.viewsets import ModelViewSet
from login.permissions import Isrestaurant
from order.models import order,order_items
from rest_framework.response import Response
from rest_framework import viewsets,status
from .permissions import IsrestaurantOwner,IsFoodOwner
from drf_spectacular.utils import extend_schema, inline_serializer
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
@extend_schema(tags=["restaurant"])
class vieworder(viewsets.ViewSet): 
    permission_classes=[Isrestaurant]
    @extend_schema(request=None,
                   responses=None,
                   summary="View accepted orders for the restaurant")
    def list(self,request):
         orders=order.objects.filter(restaurant__res_login=request.user,status='accepted')
         if not orders.exists():
              return Response({'message':"No orders available"},status=status.HTTP_200_OK)
         order_list=[]
         for items in orders:
              order_id=items.pk
              food_list=order_items.objects.filter(order_id=order_id).select_related('food_name')   
              food_items=[]
              for foods in food_list:
                   food_items.append({
                    "food_name": foods.food_name.name,
                    "food_price": foods.price,
                    "quantity": foods.quantity
                })
              order_list.append({
                  "order_id":order_id,
                  "food_list":food_items
              })
         return Response({
            "message": "Orders retrieved successfully",
            "orders": order_list
        }, status=status.HTTP_200_OK)
                   
              


            
    
   

