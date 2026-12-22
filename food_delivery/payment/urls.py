from django.urls import path
from .views import paymentViewset,addAmountViewset
urlpatterns=[path('payment/',paymentViewset.as_view({"post":"create"}),name='payment'),
             path(
                'add_amount/',
                addAmountViewset.as_view({'post': 'create'}),
                name='add_amount'
            ),]