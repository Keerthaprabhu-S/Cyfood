from rest_framework import serializers
from login.models import login
from location.models import location
from .models import restaurant,food
class restaurantSerializer(serializers.ModelSerializer):
    state=serializers.CharField(max_length=50,write_only=True)
    district=serializers.CharField(max_length=50,write_only=True)
    username = serializers.CharField(write_only=True)
    role = serializers.CharField(write_only=True)  
    class Meta:
        model=restaurant
        fields ="__all__"
        read_only_fields = ['location','res_login']
    def create(self,validated_data):         
        username = validated_data.pop('username')
        role = validated_data.pop('role')
        state=validated_data.pop('state')
        district=validated_data.pop('district')
        try:
            login_obj = login.objects.get(
                username=username,
                role=role
            )
        except login.DoesNotExist:
            raise serializers.ValidationError(
                "Login does not exist"
            )
        try:
            location_obj=location.objects.get(state=state,district=district.upper())
        except location.DoesNotExist:
            location_obj=location.objects.create(state=state,district=district.upper())

        if login_obj.role != 'restaurant':
            raise serializers.ValidationError(
                "Invalid role"
            )

        if restaurant.objects.filter(res_login=login_obj).exists():
            raise serializers.ValidationError(
                "Restaurant already exists"
            )

        return restaurant.objects.create(
            res_login=login_obj,
            location=location_obj,
            **validated_data
        )
class foodSerializer(serializers.ModelSerializer):
    phone= serializers.RegexField(
    regex=r'^[0-9]{10}\Z',
    write_only=True,
    error_messages={
        'invalid': 'Phone number must contain exactly 10 digits.'
    }
)
    class Meta:
        model=food
        fields="__all__"
        read_only_fields=['restaurant']
    def create(self,data):
        phone=data.pop('phone')
        try :
            restaurant_obj=restaurant.objects.get(phone=phone)
        except restaurant.DoesNotExist:
            raise serializers.ValidationError(
                            "restaurant does not exist"
                        )
        return food.objects.create(
        restaurant=restaurant_obj,
        **data )

        


            
    
        

