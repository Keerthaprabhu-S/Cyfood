from rest_framework import serializers
from .models import customers
class customerSerializer(serializers.ModelSerializer):    
    class Meta:
        model=customers
        fields ="__all__"
        read_only_fields = ['cus_login']
    