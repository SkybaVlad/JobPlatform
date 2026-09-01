from rest_framework import permissions
from rest_framework.permissions import DjangoModelPermissions

from base_permissions import is_same_user

class IsSameCandidate(permissions.BasePermission):
    def has_object_permission(self, request, view, obj):
        if request.user.role == "Candidate":
            if request.user.id != obj.candidate_id:
                return False
        return True

class ResumeDjangoModelPermissions(DjangoModelPermissions):
    perms_map = {
        'GET': ['%(app_label)s.view_%(model_name)s'],
        'OPTIONS': [],
        'HEAD': [],
        'POST': ['%(app_label)s.add_%(model_name)s'],
        'PUT': ['%(app_label)s.change_%(model_name)s'],
        'PATCH': ['%(app_label)s.change_%(model_name)s'],
        'DELETE': ['%(app_label)s.delete_%(model_name)s'],
    }