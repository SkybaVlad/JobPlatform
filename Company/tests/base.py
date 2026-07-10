from django.test import TestCase
from django.urls import reverse
from tests.mixins import CreateCompanyMixin, CreateRecruiterMixin, CreateCandidateMixin
from Company.tests.mixins import CreateCompanyUrlsMixin

class CompanyBaseConfig(CreateCompanyUrlsMixin,
                       CreateRecruiterMixin,
                       CreateCandidateMixin,
                       CreateCompanyMixin,
                       TestCase):
    @classmethod
    def setUpClass(cls):
        cls.recruiter = cls.create_recruiter_for_test()
        cls.candidate = cls.create_candidate_for_test()
        cls.company = cls.create_company_for_test(cls.recruiter)
        cls.company_id = cls.company.id
        cls.api_url_to_company = cls.build_api_url_to_companies()
        cls.api_url_to_specific_company = cls.build_api_url_to_specific_company(cls.company_id)
        cls.expected_url_to_company = reverse('login', query={'next':cls.api_url_to_company})
        cls.expected_url_to_specific_company = reverse('login', query={'next':cls.api_url_to_specific_company})
