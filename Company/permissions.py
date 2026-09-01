from rest_framework import permissions

class IsRecruitersCompany(permissions.BasePermission):
    def has_object_permission(self, request, view, obj):
        if request.user.role == "Recruiter":
            if request.method != "GET":
                if request.user.id != obj.recruiter_id:
                    return False
        return True