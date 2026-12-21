from rest_framework import serializers

from .models import order,order_list
class LocationSerializer(serializers.Serializer):
    state = serializers.CharField()
    district = serializers.CharField()
    address = serializers.CharField(max_length=1000)
    latitude = serializers.DecimalField(
        max_digits=9, decimal_places=6,
        min_value=-90, max_value=90
    )
    longitude = serializers.DecimalField(
        max_digits=9, decimal_places=6,
        min_value=-180, max_value=180
    )
class orderSerializer(serializers.ModelSerializer):  
    class Meta:
        model=order
        fields='__all__'
   
