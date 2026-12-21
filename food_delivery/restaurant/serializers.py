from rest_framework import serializers
from login.models import login

from .models import restaurant,food
class restaurantSerializer(serializers.ModelSerializer):
   
    class Meta:
        model=restaurant
        fields ="__all__"
        read_only_fields = ['res_login']
    def create(self,validated_data):     
       
      
        if restaurant.objects.filter(
                    res_login=validated_data['res_login']
                ).exists():
                    raise serializers.ValidationError(
                "Restaurant profile already exists" )

        

        return restaurant.objects.create(
       
            **validated_data
        )

    
class foodSerializer(serializers.ModelSerializer):
    class Meta:
        model = food
        fields = "__all__"
        read_only_fields = ['restaurant']

        


            
    
        

