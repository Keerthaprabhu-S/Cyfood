from django.urls import path,include
from rest_framework.routers import DefaultRouter
from .views import loginViewset,LoginView
app_name='login_register'
urlpatterns=[path('login_register/',loginViewset.as_view({'post':'create'}),name='registration'),
             path(
        'login_register/<str:username>/<str:role>/',
        loginViewset.as_view({'put': 'update',
            'patch': 'partial_update',
            'delete': 'destroy'})
    ),path('login/',LoginView.as_view() ,name='login')
    ]