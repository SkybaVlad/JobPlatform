from User import models as user_models
from Company import models as company_models
from Vacancy import models as vacancy_models
from Application import models as application_models
from Resume import models as resume_models

class CreateRecruiterMixin:
    @staticmethod
    def create_recruiter_for_test(username="TestRecruiter",password="TestPassword",role="Recruiter"):
        return user_models.User.objects.create(
            username=username,
            password=password,
            role=role
        )


class CreateCandidateMixin:
    @staticmethod
    def create_candidate_for_test(username="TestCandidate",password="TestPassword",role="Candidate"):
        return user_models.User.objects.create(
            username=username,
            password=password,
            role=role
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

class CreateVacancyMixin:
    @staticmethod
    def create_vacancy_for_test(
            company, vacancy_name="VacancyTestName",
            description="VacancyTestDescription",
            salary=None,status="Published", deadline=None
    ):
        return vacancy_models.Vacancy.objects.create(
            company=company,
            vacancy_name=vacancy_name,
            description=description,
            salary=salary,
            status=status,
            deadline=deadline
        )

class CreateApplicationMixin:
    @staticmethod
    def create_application_for_test(candidate, vacancy, resume, status="Pending"):
        return application_models.Application.objects.create(
            candidate=candidate,
            vacancy=vacancy,
            resume=resume,
            status=status
        )

class CreateResumeMixin:
    @staticmethod
    def create_resume_for_test(
            candidate, resume_file
    ):
        return resume_models.Resume.objects.create(
            candidate=candidate,
            resume_file=resume_file
        )