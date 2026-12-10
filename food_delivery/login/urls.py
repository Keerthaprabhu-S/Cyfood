from django.urls import path,include
from rest_framework.routers import DefaultRouter
from .views import loginViewset
urlpatterns=[path('register/',loginViewset.as_view({'post':'create'})),
             path(
        'register/<str:username>/<str:role>/',
        loginViewset.as_view({'put': 'update',
            'patch': 'partial_update',
            'delete': 'destroy'})
    ),
    ]