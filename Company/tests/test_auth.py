from Company.models import Company
from api_urls import build_api_url_to_companies, build_api_url_to_specific_company
from tests.helpers import create_recruiter_for_test, create_company_for_test, \
    configure_basic_groups_and_assign_permissions_to_groups, assign_user_to_group
from rest_framework.test import APITestCase

class AnonymousUserCompanyTests(APITestCase):
    api_url_to_companies = build_api_url_to_companies()

    @classmethod
    def setUpTestData(cls):
        cls.recruiter = create_recruiter_for_test()
        configure_basic_groups_and_assign_permissions_to_groups()
        assign_user_to_group(cls.recruiter, group_name="Recruiter")

    def test_anonymous_user_try_to_get_company(self):
        response = self.client.get(path=self.api_url_to_companies)

        self.assertEqual(response.status_code, 401)
        self.assertIn('detail', response.data)

    def test_anonymous_user_try_to_get_specific_company(self):
        company = create_company_for_test(self.recruiter)
        api_url_to_specific_company = build_api_url_to_specific_company(company.id)

        response = self.client.get(path=api_url_to_specific_company)

        self.assertEqual(response.status_code, 401)
        self.assertIn('detail', response.data)

    def test_anonymous_user_try_to_create_company(self):
        data = {
            'company_name': 'NewCompanyName',
            'description': 'NewCompanyDescription'
        }
        response = self.client.post(path=self.api_url_to_companies,data=data)

        self.assertEqual(response.status_code, 401)
        self.assertIn('detail', response.data)
        self.assertEqual(Company.objects.count(), 0)

    def test_anonymous_user_try_to_update_company_info_partly(self):
        company = create_company_for_test(self.recruiter)
        company_data = {
            'company_name': company.company_name,
            'description': company.description,
            'recruiter': self.recruiter
        }
        api_url_to_specific_company = build_api_url_to_specific_company(company.id)
        data = {
            'description': 'UpdatedCompanyDescription',
        }

        response = self.client.patch(path=api_url_to_specific_company, data=data)

        self.assertEqual(response.status_code, 401)
        self.assertIn('detail', response.data)
        company.refresh_from_db()
        self.assertEqual(company.description, company_data['description'])
        self.assertEqual(company.company_name, company_data['company_name'])
        self.assertEqual(company.recruiter, company_data['recruiter'])

    def test_anonymous_user_try_to_update_company_info_completely(self):
        company = create_company_for_test(self.recruiter)
        company_data = {
            'company_name': company.company_name,
            'description': company.description,
            'recruiter': self.recruiter
        }
        api_url_to_specific_company = build_api_url_to_specific_company(company.id)
        data = {
            'company_name': 'UpdatedCompanyName',
            'description': 'UpdatedCompanyDescription',
        }

        response = self.client.put(path=api_url_to_specific_company, data=data)

        self.assertEqual(response.status_code, 401)
        self.assertIn('detail', response.data)
        company.refresh_from_db()
        self.assertEqual(company.description, company_data['description'])
        self.assertEqual(company.company_name, company_data['company_name'])
        self.assertEqual(company.recruiter, company_data['recruiter'])

    def test_anonymous_user_try_to_delete_company(self):
        company = create_company_for_test(self.recruiter)
        api_url_to_specific_company = build_api_url_to_specific_company(company.id)

        response = self.client.delete(path=api_url_to_specific_company)

        self.assertEqual(response.status_code, 401)
        self.assertIn('detail', response.data)
        self.assertTrue(Company.objects.filter(id=company.id).exists())
