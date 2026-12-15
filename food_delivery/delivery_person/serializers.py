from rest_framework import serializers
from .models import delivery_person
from login.models import login
from location.models import location
class deliverySerializer(serializers.ModelSerializer):
    state=serializers.CharField(max_length=50,write_only=True)
    district=serializers.CharField(max_length=50,write_only=True)
    username = serializers.CharField(write_only=True)
    role = serializers.CharField(write_only=True)
    class Meta:
        model=delivery_person
        fields="__all__"
        read_only_fields = ['location','delivery_login']
    
    def create(self, validated_data):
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
        

        if login_obj.role != 'delivery_person':
            raise serializers.ValidationError(
                "Invalid role"
            )

        if delivery_person.objects.filter(delivery_login=login_obj).exists():
            raise serializers.ValidationError(
                "delivery_person already exists"
            )

        return delivery_person.objects.create(
            location=location_obj,
            delivery_login=login_obj,
            **validated_data
        )
