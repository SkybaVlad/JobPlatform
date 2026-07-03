from User import models as user_models
from Company import models as company_models

class CreateRecruiterMixin:
    @staticmethod
    def create_recruiter_for_test(username="TestRecruiter"):
        return user_models.User.objects.create(
            username=username,
            role="Recruiter"
        )


class CreateCandidateMixin:
    @staticmethod
    def create_candidate_for_test(username="TestCandidate"):
        return user_models.User.objects.create(
            username=username,
            role="Candidate"
        )


class CreateCompanyMixin:
    @staticmethod
    def create_company_for_test(
            recruiter: user_models.User,
            company_name="TestCompany",
            description="Test Company Description"
    ):
        return company_models.Company.objects.create(
            company_name=company_name,
            description=description,
            recruiter=recruiter
        )