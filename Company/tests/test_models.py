from django.test import TestCase
from rest_framework.exceptions import ValidationError
from Company import models as company_models
from tests.mixins import CreateRecruiterMixin, CreateCompanyMixin

class CompanyModelTests(CreateRecruiterMixin, CreateCompanyMixin, TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.recruiter = cls.create_recruiter_for_test()
        cls.company = cls.create_company_for_test(cls.recruiter)

class CompanyModelCRUDTests(CompanyModelTests):

    def test_company_created(self):
        self.assertIn(self.company, company_models.Company.objects.all())

    def test_get_company(self):
        found_company = company_models.Company.objects.get(id=self.company.id)
        self.assertIsInstance(found_company, company_models.Company)
        self.assertEqual(found_company.id, self.company.id)
        self.assertEqual(found_company.company_name, self.company.company_name)

    def test_update_company(self):
        self.company.company_name = "UpdatedTestCompany"
        self.company.save()
        found_updated_company = company_models.Company.get(id=self.company.id)
        self.assertEqual(found_updated_company.company_name, self.company.company_name)

    def test_delete_company(self):
        self.company.delete()
        self.assertNotIn(self.company, company_models.Company.objects.all())

class CompanyInvalidInput(CreateRecruiterMixin, CreateCompanyMixin, TestCase):

    def test_create_company_without_name(self):
        recruiter = self.create_recruiter_for_test()
        with self.assertRaises(ValidationError):
            self.create_company_for_test(recruiter,company_name="")

    def test_create_company_with_not_existing_recruiter(self):
        with self.assertRaises(ValidationError):
            self.create_company_for_test(recruiter=None)

class CompanyValidInput(CreateCompanyMixin, CreateRecruiterMixin, TestCase):

    @classmethod
    def setUpTestData(cls):
        cls.recruiter = cls.create_recruiter_for_test()

    def test_create_company_with_existing_recruiter(self):
        company = self.create_company_for_test(self.recruiter, company_name="NewTestCompany1",description="NewTestCompanyDescription")
        self.assertTrue(company_models.Company.objects.filter(company_name=company.company_name).exists())

        company = self.create_company_for_test(self.recruiter,company_name="NewTestCompany2", description="NewTestCompanyDescription")
        self.assertTrue(company_models.Company.objects.filter(company_name=company.company_name).exists())

    def test_create_company_without_description(self):
        company = self.create_company_for_test(self.recruiter,company_name='NewTestCompany', description="")
        self.assertTrue(company_models.Company.objects.filter(company_name=company.company_name).exists())

    def test_create_company_with_same_name_and_description(self):
        company = self.create_company_for_test(self.recruiter, company_name="NewTestCompany",
                                               description="NewTestCompanyDescription")
        self.assertTrue(company_models.Company.objects.filter(company_name=company.company_name).exists())

        self.create_company_for_test(self.recruiter, company_name="NewTestCompany",
                                               description="NewTestCompanyDescription")

        self.assertTrue(company_models.Company.objects.count(), 2)