from rest_framework.permissions import BasePermission
class IsCustomerOwner(BasePermission):
    def has_object_permission(self, request, view, obj):
        return obj.cus_login_id == request.user.pk