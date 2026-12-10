from rest_framework import serializers
from rest_framework.validators import UniqueTogetherValidator
from django.contrib.auth.hashers import make_password
from .models import login
class loginSerializer(serializers.Serializer):
    role_status=[('customer','customer'),
                     ('delivery_person','Delivery_person'),
                     ('restaurant_manager','Restaurant_manager')]
    username=serializers.CharField(min_length=5,max_length=50)
    password=serializers.CharField(max_length=10,min_length=8, write_only=True, trim_whitespace=False)
    role=serializers.ChoiceField(choices=role_status,default='customer')
    created_at=serializers.DateTimeField(read_only=True)

    class Meta:
        validators = [
                     UniqueTogetherValidator(
                         queryset=login.objects.all(),
                         fields=['username','role'],
                          message="username already exists for this role "
                     )
        ]
    def create(self, validated_data):
        validated_data['password'] = make_password(validated_data['password'])
        return login.objects.create(**validated_data)
    def update(self, instance, validated_data):
        instance.username = validated_data.get('username', instance.username)
        instance.role = validated_data.get('role', instance.role)
        if 'password' in validated_data:
            instance.password = make_password(validated_data['password'])
        instance.save()
        return instance