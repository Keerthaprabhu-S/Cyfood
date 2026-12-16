from rest_framework import serializers
from django.contrib.auth import get_user_model


User = get_user_model()
class loginSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['username', 'password','role']
        extra_kwargs = {
            'password': {'write_only': True,
                         }
            
        }

       
    def create(self, validated_data):
      return User.objects.create_user(**validated_data)
    def update(self, instance, validated_data):
        instance.username = validated_data.get('username', instance.username)
        
        if 'password' in validated_data:
            instance.set_password(validated_data['password'])
        instance.save()
        return instance