from django.urls import path
from .views import res_avai_viewset,del_avai_viewset,foodsViewset
app_name='orders'
urlpatterns=[path('location/',res_avai_viewset.as_view({'post': 'create'}),name='restaurant_availability'),
             path('order/',del_avai_viewset.as_view({'post':'create'}),name='order_list'),
             path('foodlist/',foodsViewset.as_view({'post':'create'}),name='food_list')]
