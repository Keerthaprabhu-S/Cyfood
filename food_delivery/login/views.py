from django.shortcuts import get_object_or_404
from django.contrib.auth import get_user_model
from drf_spectacular.utils import extend_schema
from rest_framework.permissions import AllowAny, IsAuthenticated
from django.urls import reverse
from rest_framework import viewsets, status
from rest_framework.response import Response
from .serializers import loginSerializer
from .permissions import Isowner

User = get_user_model()


@extend_schema(tags=["Login"])
class loginViewset(viewsets.ViewSet):

    def get_permissions(self):
        if self.action == 'create':
            return [AllowAny()]
        return [IsAuthenticated(), Isowner()]

    @extend_schema(
        request=loginSerializer,
        summary="Register a new user",
        auth=[]
    )
    def create(self, request):
        serializer = loginSerializer(data=request.data)

        if serializer.is_valid():
            serializer.save()

            return Response({
                "message": "Login registered successfully",
                "next_step": {
                    "method": "POST",
                    "url": reverse('login_register:token')
                }
            }, status=status.HTTP_201_CREATED)

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )

    @extend_schema(
        request=loginSerializer,
        summary="Update login details"
    )
    def partial_update(self, request, username):
        obj = get_object_or_404(
            User, username=username
        )
        self.check_object_permissions(request, obj)

        serializer = loginSerializer(
            obj,
            data=request.data,
            partial=True
        )

        if serializer.is_valid():
            serializer.save()

            return Response(
                {"message": "Login updated successfully"},
                status=status.HTTP_200_OK
            )

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )