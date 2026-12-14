from django.shortcuts import get_object_or_404
from django.contrib.auth.hashers import check_password
from rest_framework.views import APIView
from django.urls import reverse
from rest_framework import viewsets,status
from rest_framework.response import Response
from .serializers import loginSerializer
from .models import login
class loginViewset(viewsets.ViewSet): 
    def create(self,request):
        serializer=loginSerializer(data=request.data)
        if serializer.is_valid():
            obj =serializer.save()
            registration_urls = {
                        'customer': 'customer:customer-list',
                        'delivery_person': 'delivery_person:delivery-list',
                        'restaurant': 'restaurant:restaurant-list'
                        }
                     
            return Response({
            "message": "Login registered successfully",
            
            "next_step": {
                "method": "POST",
                "url": reverse(registration_urls[obj.role])
            }
            }, status=status.HTTP_201_CREATED)

            
        return Response(serializer.errors,status=400)
    def update(self,request,username,role):
                obj=get_object_or_404(login,username=username,role=role)
                serializer=loginSerializer(obj,data=request.data)
                if serializer.is_valid():
                    serializer.save()
                    return Response({"message": "login updated successfully"},status=200)
                return Response(status=400)

    def partial_update(self,request,username,role):
            obj=get_object_or_404(login,username=username,role=role)
            serializer=loginSerializer(obj,data=request.data,partial=True)
            if serializer.is_valid():
                serializer.save()
                return Response({"message": "login updated successfully"},status=200)
            return Response(status=400)
    def destroy(self,request,username,role):
         obj=get_object_or_404(login,username=username,role=role)
         obj.delete()
         return Response(status=204)
class LoginView(APIView):

    def post(self, request):
        username = request.data.get('username')
        password = request.data.get('password')
        role=request.data.get('role')

        if not username or not password or not role:
            return Response(
                {"message": "Username ,password and role are required"},
                status=400
            )

        try:
            obj = login.objects.get(username=username,role=role)
        except login.DoesNotExist:
            return Response(
                {"message": "Invalid credentials"},
                status=401
            )

        if check_password(password, obj.password):
            return Response(
                {"message": "Login successful"},
                status=200
            )

        return Response(
            {"message": "Invalid credentials"},
            status=401
        )
                  

        
                        

    
