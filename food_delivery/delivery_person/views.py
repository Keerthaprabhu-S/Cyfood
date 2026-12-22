
from .models import delivery_person
from .serializers import deliverySerializer
from rest_framework.viewsets import ModelViewSet
from login.permissions import Isdelivery_person
from .permissions import Isdelivery_personOwner
class deliveryViewset(ModelViewSet):
  queryset=delivery_person.objects.all()
  serializer_class=deliverySerializer
  permission_classes=[Isdelivery_person,Isdelivery_personOwner]
  lookup_field = 'delivery_login__username'
  lookup_url_kwarg = 'username'
  def get_queryset(self):
    return delivery_person.objects.filter(
        delivery_login=self.request.user
    )
  def perform_create(self, serializer):
    serializer.save(delivery_login=self.request.user)

  
