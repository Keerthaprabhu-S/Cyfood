from rest_framework.permissions import BasePermission
class IsrestaurantOwner(BasePermission):
    def has_object_permission(self, request, view, obj):
        return obj.res_login_id == request.user.pk
class IsFoodOwner(BasePermission):
    def has_object_permission(self, request, view, obj):
        return obj.restaurant.res_login_id == request.user.pk