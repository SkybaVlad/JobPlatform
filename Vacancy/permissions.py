from rest_framework import permissions

from Company.models import Company
from base_permissions import is_same_user

class IsSameRecruiter(permissions.BasePermission):
    def has_object_permission(self, request, view, obj):
        if request.user.role == "Recruiter":
            if request.user.id != obj.company.recruiter_id:
                return False
        return True