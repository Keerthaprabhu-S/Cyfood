from django.urls import include
from .views import deliveryViewset
from django.urls import path,include
from rest_framework.routers import DefaultRouter
router=DefaultRouter()
router.register('delivery',deliveryViewset,basename='delivery')
app_name='delivery_person'
urlpatterns = [
    path('', include(router.urls))
]
