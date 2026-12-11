from django.urls import path,include
from rest_framework.routers import DefaultRouter
from .views import restaurantViewset
router=DefaultRouter()
router.register('restaurant',restaurantViewset,basename='restaurant')
app_name='restaurant'
urlpatterns = [
    path('', include(router.urls))
]