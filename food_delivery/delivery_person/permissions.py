from rest_framework.permissions import BasePermission
class Isdelivery_personOwner(BasePermission):
    def has_object_permission(self, request, view, obj):
        return obj.delivery_login_id == request.user.pk