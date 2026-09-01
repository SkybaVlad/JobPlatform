from rest_framework.permissions import BasePermission, DjangoModelPermissions

from Application.utils import get_vacancy_select_related_to_company_or_404

class ApplicationModelPermissions(DjangoModelPermissions):
    perms_map = {
        'GET': ['%(app_label)s.view_%(model_name)s'],
        'OPTIONS': [],
        'HEAD': [],
        'POST': ['%(app_label)s.add_%(model_name)s'],
        'PUT': ['%(app_label)s.change_%(model_name)s'],
        'PATCH': ['%(app_label)s.change_%(model_name)s'],
        'DELETE': ['%(app_label)s.delete_%(model_name)s'],
    }


class WithdrawPermission(DjangoModelPermissions):
    perms_map = {
        'PATCH': ['%(app_label)s.withdraw_%(model_name)s']
    }

class RecruiterCanCheckOnlyApplicationsForOwnCreatedVacancy(BasePermission):
    message = "Recruiter can not check application applied for not his vacancy"

    def has_permission(self, request, view):
        if request.user.role == "Recruiter":
            vacancy = get_vacancy_select_related_to_company_or_404(
                vacancy_id=view.kwargs["vacancy_id"]
            )
            if vacancy.company.recruiter_id != request.user.id:
                return False
        return True

class RecruiterIsForbidden(BasePermission):
    message = "Recruiter is forbidden to send this method"

    def has_permission(self, request, view):
        if request.user.role == "Recruiter":
            return False
        return True

class CandidateCanNotAccessOtherCandidateApplications(BasePermission):
    message = "Candidate can not access not own applications"

    def has_permission(self, request, view):
        if request.user.role == "Candidate":
            if request.user.id != view.kwargs['user_id']:
                return False
        return True

class CandidateCanOnlyCreateApplication(BasePermission):
    message = "Candidate can not check applications applied for a specific vacancy"

    def has_permission(self, request, view):
        if request.user.role == "Candidate":
            if request.method != "POST":
                print('candidate cannot')
                return False
        return True