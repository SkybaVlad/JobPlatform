from django.test import TestCase
from Company.tests.mixins import CreateCompanyUrlsMixin
from tests.mixins import CreateRecruiterMixin, CreateCompanyMixin, CreateCandidateMixin


class CompanyBaseConfig(CreateCompanyUrlsMixin,CreateRecruiterMixin, CreateCandidateMixin, CreateCompanyMixin, TestCase):
    # this class provides basic configs
    @classmethod
    def setUpClass(cls):
        cls.recruiter = cls.create_recruiter_for_test()
        cls.candidate = cls.create_candidate_for_test()
        cls.company = cls.create_company_for_test(cls.recruiter)
        cls.company_id = cls.company.id
        cls.api_url_to_company = cls.build_api_url_to_companies()
        cls.api_url_to_specific_company = cls.build_api_url_to_specific_company(cls.company_id)

