from django.test import TestCase
from django.urls import reverse
from tests.mixins import CreateRecruiterMixin, CreateCandidateMixin, CreateCompanyMixin, CreateVacancyMixin


class VacancyBaseTests(CreateCandidateMixin,
                        CreateRecruiterMixin,
                        CreateCompanyMixin,
                        CreateVacancyMixin,
                        TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.candidate = cls.create_candidate_for_test()
        cls.recruiter = cls.create_recruiter_for_test()
        cls.company = cls.create_company_for_test(cls.recruiter)
        cls.vacancy = cls.create_vacancy_for_test(cls.company)
        cls.api_url_to_vacancies = reverse('vacancies')
        cls.api_url_to_specific_vacancy = reverse('vacancy-detail', args=[cls.vacancy.id])
