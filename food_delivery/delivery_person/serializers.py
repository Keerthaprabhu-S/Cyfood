from rest_framework import serializers
from .models import delivery_person

from location.models import location
class deliverySerializer(serializers.ModelSerializer):
    state=serializers.CharField(max_length=50,write_only=True)
    district=serializers.CharField(max_length=50,write_only=True)
    
    class Meta:
        model=delivery_person
        fields="__all__"
        read_only_fields = ['location','delivery_login']
    
    def create(self, validated_data):        
        state=validated_data.pop('state')
        district=validated_data.pop('district')

        
        try:                         
            location_obj=location.objects.get(state=state,district=district.upper())
        except location.DoesNotExist:
            location_obj=location.objects.create(state=state,district=district.upper())
        if delivery_person.objects.filter(
            delivery_login=validated_data['delivery_login']
        ).exists():
            raise serializers.ValidationError(
        "Delivery person profile already exists" )

        

        

        return delivery_person.objects.create(
            location=location_obj,
            
            **validated_data
        )
    def update(self, instance, validated_data):
        state = validated_data.pop(
            'state', instance.location.state
        )
        district = validated_data.pop(
            'district', instance.location.district
        )

        location_obj, created = location.objects.get_or_create(
            state=state,
            district=district.upper()
        )

        validated_data['location'] = location_obj

        return super().update(instance, validated_data)
