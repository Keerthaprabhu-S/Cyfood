from django.shortcuts import render
from .serializers import customerSerializer
from .models import customers
from rest_framework.viewsets import ModelViewSet
from login.permissions import Iscustomer
from .permissions import IsCustomerOwner
class customerViewset(ModelViewSet):    
    queryset=customers.objects.all()
    serializer_class=customerSerializer
    permission_classes = [Iscustomer,IsCustomerOwner]
    lookup_field = 'cus_login__username'
    lookup_url_kwarg = 'username'
    def get_queryset(self):
        return customers.objects.filter(
            cus_login=self.request.user
        )
    def perform_create(self, serializer):
     serializer.save(cus_login=self.request.user)
    

