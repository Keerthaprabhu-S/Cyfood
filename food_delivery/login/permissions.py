from rest_framework.permissions import BasePermission
class Iscustomer(BasePermission):
    def has_permission(self, request, view):
        return bool(request.user.is_authenticated and request.user.role=='customer')
class Isdelivery_person(BasePermission):
    def has_permission(self, request, view):
        return bool(request.user.is_authenticated and request.user.role=='delivery_person')
class Isrestaurant(BasePermission):
    def has_permission(self, request, view):
        return bool(request.user.is_authenticated and request.user.role=='restaurant')
class Isowner(BasePermission):
    
    def has_object_permission(self, request, view, obj):
        return bool(obj.pk==request.user.pk)