from django.shortcuts import get_object_or_404
from rest_framework import viewsets,status
from rest_framework.response import Response
from .serializers import loginSerializer
from .models import login
class loginViewset(viewsets.ViewSet): 
    def create(self,request):
        serializer=loginSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response( {"message": "login id created successfully"},
                               status=201                            
                            )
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
         

    
