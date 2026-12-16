from rest_framework import serializers
from login.models import login
from location.models import location
from .models import restaurant,food
class restaurantSerializer(serializers.ModelSerializer):
    state=serializers.CharField(max_length=50,write_only=True)
    district=serializers.CharField(max_length=50,write_only=True)
    
    class Meta:
        model=restaurant
        fields ="__all__"
        read_only_fields = ['location','res_login']
    def create(self,validated_data):         
       
        state=validated_data.pop('state')
        district=validated_data.pop('district')
        
        try:
            location_obj=location.objects.get(state=state,district=district.upper())
        except location.DoesNotExist:
            location_obj=location.objects.create(state=state,district=district.upper())
        if restaurant.objects.filter(
                    res_login=validated_data['res_login']
                ).exists():
                    raise serializers.ValidationError(
                "Restaurant profile already exists" )

        

        return restaurant.objects.create(
            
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
    
            location_obj,created = location.objects.get_or_create(
                state=state,
                district=district.upper()
            )
    
            validated_data['location'] = location_obj
    
            return super().update(instance, validated_data)
    
class foodSerializer(serializers.ModelSerializer):
    class Meta:
        model = food
        fields = "__all__"
        read_only_fields = ['restaurant']

        


            
    
        

