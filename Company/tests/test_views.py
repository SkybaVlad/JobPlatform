from rest_framework.test import APITestCase

from Company.models import Company
from api_urls import build_api_url_to_companies, build_api_url_to_specific_company
from tests.base import create_recruiter_for_test, \
    configure_basic_groups_and_assign_permissions_to_groups, assign_user_to_group, RecruiterCandidateGroupsConfiguration
from tests.helpers import create_company_for_test


class CompanyViewsTests(RecruiterCandidateGroupsConfiguration):
    api_url_to_companies = build_api_url_to_companies()

    def test_candidate_access_companies(self):
        first_company = create_company_for_test(company_name="First Company", recruiter=self.recruiter)
        second_company = create_company_for_test(company_name="Second Company", recruiter=self.recruiter)
        third_company = create_company_for_test(company_name="Third Company", recruiter=self.recruiter)

        self.client.force_authenticate(self.candidate)
        response = self.client.get(self.api_url_to_companies)

        self.assertEqual(response.status_code, 200)

        returned_ids = {d['id'] for d in response.data}
        expected_ids = {first_company.id, second_company.id, third_company.id}

        self.assertEqual(returned_ids, expected_ids)

    def test_candidate_accesses_specific_company(self):
        company = create_company_for_test(recruiter=self.recruiter, company_name="Test Company")
        api_url_to_specific_company = build_api_url_to_specific_company(company_id=company.id)
        self.client.force_authenticate(self.candidate)

        response = self.client.get(api_url_to_specific_company)

        self.assertEqual(response.status_code, 200)

        self.assertEqual(response.data["id"], company.id)
        self.assertEqual(response.data['recruiter'], company.recruiter.id)
        self.assertEqual(response.data['company_name'], company.company_name)
        self.assertEqual(response.data['description'], company.description)

    def test_recruiter_creates_company(self):
        data = {
            'company_name': 'NewCompanyName',
            'description': 'NewCompanyDescription'
        }
        self.client.force_authenticate(self.recruiter)

        response = self.client.post(data=data, path=self.api_url_to_companies)

        self.assertEqual(response.status_code, 201)

        self.assertEqual(response.data['company_name'], data['company_name'])
        self.assertEqual(response.data['description'], data['description'])
        self.assertEqual(response.data['recruiter'], self.recruiter.id)

        company_id = response.data['id']
        company = Company.objects.get(id=company_id)

        self.assertEqual(company.company_name, data['company_name'])
        self.assertEqual(company.description, data['description'])
        self.assertEqual(company.recruiter, self.recruiter)

    def test_recruiter_partly_updates_company(self):
        company = create_company_for_test(recruiter=self.recruiter, company_name="Test Company")
        company_id = company.id
        api_url_to_specific_company = build_api_url_to_specific_company(company_id=company_id)
        data = {
            'company_name': 'UpdatedCompanyName',
            'description': 'UpdatedCompanyDescription'
        }
        self.client.force_authenticate(self.recruiter)

        response = self.client.patch(data=data, path=api_url_to_specific_company)

        self.assertEqual(response.status_code, 200)

        self.assertEqual(response.data['id'], company_id)
        self.assertEqual(response.data['company_name'], data['company_name'])
        self.assertEqual(response.data['description'], data['description'])
        self.assertEqual(response.data['recruiter'], self.recruiter.id)

        company.refresh_from_db()
        self.assertEqual(company.id, company_id)
        self.assertEqual(company.company_name, data['company_name'])
        self.assertEqual(company.description, data['description'])
        self.assertEqual(company.recruiter, self.recruiter)

    def test_recruiter_deletes_company(self):
        company = create_company_for_test(recruiter=self.recruiter, company_name="Test Company")
        api_url_to_specific_company = build_api_url_to_specific_company(company_id=company.id)

        self.client.force_authenticate(self.recruiter)

        response = self.client.delete(path=api_url_to_specific_company)

        self.assertEqual(response.status_code, 204)
        self.assertFalse(Company.objects.filter(id=company.id).exists())

class InvalidInputViewsTests(APITestCase):
    @classmethod
    def setUpTestData(cls):
        cls.recruiter = create_recruiter_for_test()
        cls.api_url_to_companies = build_api_url_to_companies()
        configure_basic_groups_and_assign_permissions_to_groups()
        assign_user_to_group(user=cls.recruiter, group_name="Recruiter")

    def setUp(self):
        self.client.force_authenticate(self.recruiter)

    def test_recruiter_cant_create_company_with_blank_company_name(self):
        data = {
            'company_name': '',
            'description': 'TestCompanyDescription'
        }

        response = self.client.post(path=self.api_url_to_companies, data=data)

        self.assertEqual(response.status_code, 400)
        self.assertIn('company_name', response.data)
        self.assertEqual(Company.objects.count(), 0)

    def test_recruiter_send_unknown_fields_to_create_company(self):
        data = {
            'company_name': 'Test Company Name',
            'description': 'TestCompanyDescription',
            'address': "Some Address"
        }

        response = self.client.post(path=self.api_url_to_companies, data=data)

        self.assertEqual(response.status_code, 400)
        self.assertIn('address', response.data)
        self.assertEqual(Company.objects.count(), 0)

    def test_recruiter_cannot_create_company_with_duplicate_name_and_description(self):
        orig_company = Company.objects.create(
            company_name="CompanyName",
            recruiter=self.recruiter,
            description="Description"
        )

        company_data = {
            "company_name" : orig_company.company_name,
            "recruiter": self.recruiter.id,
            "description": orig_company.description
        }

        response = self.client.post(
            path=build_api_url_to_companies(),
            data=company_data
        )

        self.assertEqual(response.status_code, 400)
        self.assertEqual(Company.objects.filter(company_name=orig_company.company_name).count(), 1)

class NotExistingCompanyViewsTests(RecruiterCandidateGroupsConfiguration):
    unreal_company_id = 99999
    api_url_to_specific_company = build_api_url_to_specific_company(unreal_company_id)

    def test_candidate_try_to_access_non_existing_company(self):
        self.client.force_authenticate(self.candidate)
        response = self.client.get(path=self.api_url_to_specific_company)

        self.assertEqual(response.status_code, 404)
        self.assertIn('detail', response.data)

    def test_recruiter_try_to_partly_update_non_existing_company(self):
        data = {
            'company_name': 'UpdatedCompanyName',
        }
        self.client.force_authenticate(self.recruiter)

        response = self.client.patch(data=data, path=self.api_url_to_specific_company)

        self.assertEqual(response.status_code, 404)
        self.assertIn('detail', response.data)

    def test_recruiter_try_to_completely_update_non_existing_company(self):
        data = {
            'company_name': 'UpdatedCompanyName',
            'description': 'UpdatedCompanyDescription'
        }
        self.client.force_authenticate(self.recruiter)

        response = self.client.put(data=data, path=self.api_url_to_specific_company)

        self.assertEqual(response.status_code, 404)
        self.assertIn('detail', response.data)

    def test_recruiter_try_to_delete_non_existing_company(self):
        self.client.force_authenticate(self.recruiter)
        response = self.client.delete(self.api_url_to_specific_company)

        self.assertEqual(response.status_code, 404)
        self.assertIn('detail', response.data)

class CompanyFilterTests(RecruiterCandidateGroupsConfiguration):
    api_url_to_companies = build_api_url_to_companies()

    def test_filter_based_on_company_name(self):
        first_matching_company = create_company_for_test(
            company_name="AZ16",
            recruiter=self.recruiter
        )

        second_matching_company = create_company_for_test(
            company_name="AZ16WAC",
            recruiter=self.recruiter
        )

        create_company_for_test(
            company_name="Modern Technology",
            recruiter=self.recruiter
        )

        query_params = {
            'company_name': "AZ"
        }

        self.client.force_authenticate(self.candidate)

        response = self.client.get(path=self.api_url_to_companies, query_params=query_params)

        self.assertEqual(response.status_code, 200)
        returned_ids = {d['id'] for d in response.data}
        expected_ids = {first_matching_company.id, second_matching_company.id}
        self.assertEqual(expected_ids, returned_ids)