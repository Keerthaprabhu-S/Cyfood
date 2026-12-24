from django.urls import path,include
from rest_framework.routers import DefaultRouter
from .views import restaurantViewset,foodViewset,vieworder
router=DefaultRouter()
router.register('restaurant',restaurantViewset,basename='restaurant')
router.register('food', foodViewset, basename='food')
app_name='restaurant'
urlpatterns = [
    path('', include(router.urls)),
    path('vieworder/',vieworder.as_view({'get':'list'}),name='restauant_orders'),

]