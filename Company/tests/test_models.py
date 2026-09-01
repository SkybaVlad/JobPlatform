from django.test import TestCase
from Company import models as company_models
from django.db import IntegrityError

from Company.models import Company
from tests.helpers import create_company_for_test, create_recruiter_for_test, \
    configure_basic_groups_and_assign_permissions_to_groups, assign_user_to_group


class CompanyValidInput(TestCase):

    @classmethod
    def setUpTestData(cls):
        configure_basic_groups_and_assign_permissions_to_groups()

        cls.recruiter = create_recruiter_for_test()

    def test_create_two_companies_with_the_same_names_but_different_descriptions(self):
        first_recruiter = create_recruiter_for_test(
            username="First Recruiter"
        )
        assign_user_to_group(first_recruiter, "Recruiter")

        second_recruiter = create_recruiter_for_test(
            username="Second Recruiter"
        )
        assign_user_to_group(second_recruiter, "Recruiter")

        create_company_for_test(
            company_name="Test Company",
            description="First Company Description",
            recruiter=first_recruiter)

        create_company_for_test(
            company_name="Test Company",
            description="Second Company Description",
            recruiter=second_recruiter)

        self.assertTrue(company_models.Company.objects.filter(company_name="Test Company").count() == 2)
        self.assertTrue(company_models.Company.objects.filter(recruiter=first_recruiter).exists())
        self.assertTrue(company_models.Company.objects.filter(recruiter=second_recruiter).exists())