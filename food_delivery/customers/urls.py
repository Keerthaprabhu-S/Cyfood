from django.urls import path,include
from rest_framework.routers import DefaultRouter
from .views import customerViewset
router=DefaultRouter()
router.register('customer',customerViewset,basename='customer')
app_name='customer'
urlpatterns = [
    path('', include(router.urls))
]