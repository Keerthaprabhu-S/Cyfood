from django.urls import path
from .views import res_avai_viewset,del_avai_viewset,foodsViewset,delivery_orders,order_acceptance,restaurant_acceptance
app_name='orders'
urlpatterns=[path('location/',res_avai_viewset.as_view({'post': 'create'}),name='restaurant_availability'),
             path('order/',del_avai_viewset.as_view({'post':'create'}),name='order_list'),
             path('foodlist/',foodsViewset.as_view({'post':'create'}),name='food_list'),
             path('delivery_orders/',delivery_orders.as_view({"get":"list"}),name='order_list'),
             path('order_acceptance/',order_acceptance.as_view({"post":"create"}),name='order_acceptance'),
             path('restaurant_acceptance/',restaurant_acceptance.as_view({"post":"create"}),name='restaurant_acceptance')]
