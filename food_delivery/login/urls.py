from django.urls import path
from rest_framework_simplejwt.views import TokenBlacklistView
from rest_framework_simplejwt.views import (TokenObtainPairView,TokenRefreshView,TokenVerifyView)
from .views import loginViewset
app_name='login_register'
urlpatterns=[path('login_register/',loginViewset.as_view({'post':'create'}),name='registration'),
             path(
        'login_register/<str:username>/',
        loginViewset.as_view({
            'patch': 'partial_update'
            })
    ),
    path('login/',TokenObtainPairView.as_view(),name='token'),
    path('token/refresh/',TokenRefreshView.as_view(),name='refresh'),
    path('token/verify/',TokenVerifyView.as_view(),name='token_verify'),
    path(
    'api/logout/',
    TokenBlacklistView.as_view(),
    name='token_blacklist'
),

    ]