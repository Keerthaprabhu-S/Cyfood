from rest_framework import serializers
from .models import customers
from login.models import login
class customerSerializer(serializers.ModelSerializer):
    username = serializers.CharField(write_only=True)
    role = serializers.CharField(write_only=True)
    class Meta:
        model=customers
        fields ="__all__"
        read_only_fields = ['cus_login']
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

        if login_obj.role != 'customer':
            raise serializers.ValidationError(
                "Invalid role"
            )

        if customers.objects.filter(cus_login=login_obj).exists():
            raise serializers.ValidationError(
                "Customer already exists"
            )

        return customers.objects.create(
            cus_login=login_obj,
            **validated_data
        )

    