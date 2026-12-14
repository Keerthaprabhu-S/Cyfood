from rest_framework import serializers
from .models import delivery_person
from login.models import login
class deliverySerializer(serializers.ModelSerializer):
    username = serializers.CharField(write_only=True)
    role = serializers.CharField(write_only=True)
    class Meta:
        model=delivery_person
        fields="__all__"
        read_only_fields = ['delivery_login']
    def create(self, validated_data):
        username = validated_data.pop('username')
        role = validated_data.pop('role')

        try:
            login_obj = login.objects.get(
                username=username,
                role=role
            )
        except login.DoesNotExist:
            raise serializers.ValidationError(
                "Login does not exist"
            )

        if login_obj.role != 'delivery_person':
            raise serializers.ValidationError(
                "Invalid role"
            )

        if delivery_person.objects.filter(delivery_login=login_obj).exists():
            raise serializers.ValidationError(
                "delivery_person already exists"
            )

        return delivery_person.objects.create(
            delivery_login=login_obj,
            **validated_data
        )
