from rest_framework import serializers
from .models import delivery_person


class deliverySerializer(serializers.ModelSerializer):
    class Meta:
        model=delivery_person
        fields="__all__"
        read_only_fields = ['delivery_login']
    
    def create(self, validated_data):        
                  
        if delivery_person.objects.filter(
            delivery_login=validated_data['delivery_login']
        ).exists():
            raise serializers.ValidationError(
        "Delivery person profile already exists" )     

        

        return delivery_person.objects.create(          
            
            **validated_data
        )
    