from Company.models import Company
from api_urls import build_api_url_to_specific_company, build_api_url_to_companies
from tests.helpers import create_company_for_test
from tests.base import RecruiterCandidateGroupsConfiguration

class IntegrationTests(RecruiterCandidateGroupsConfiguration):
    api_url_to_companies = build_api_url_to_companies()
    def test_recruiter_delete_company_and_candidate_access_it(self):
        company = create_company_for_test(recruiter=self.recruiter, company_name="TestCompanyName")
        api_url_to_specific_company = build_api_url_to_specific_company(company_id=company.id)

        self.client.force_authenticate(self.recruiter)

        response = self.client.delete(path=api_url_to_specific_company)
        self.assertEqual(response.status_code, 204)
        self.assertFalse(Company.objects.filter(id=company.id).exists())

        self.client.force_authenticate(self.candidate)

        response = self.client.get(path=api_url_to_specific_company)
        self.assertEqual(response.status_code, 404)
        self.assertIn('detail', response.data)

    def test_recruiter_create_company_and_candidate_access_it(self):
        test_data = {
            'company_name':'NewTestCompany',
            'description': ''
        }

        self.client.force_authenticate(self.recruiter)
        response = self.client.post(data=test_data, path=self.api_url_to_companies)

        self.assertEqual(response.status_code, 201)

        created_company_id = response.data.get('id')
        api_url_to_specific_company = build_api_url_to_specific_company(created_company_id)

        self.client.force_authenticate(self.candidate)

        response = self.client.get(path=api_url_to_specific_company)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['id'], created_company_id)

    def test_recruiter_update_company_name_and_candidate_access_it(self):
        company = create_company_for_test(recruiter=self.recruiter, company_name="TestCompanyName")
        api_url_to_specific_company = build_api_url_to_specific_company(company_id=company.id)
        data = {
            'company_name': 'UpdatedCompanyName'
        }
        self.client.force_authenticate(self.recruiter)

        response = self.client.patch(data=data, path=api_url_to_specific_company)
        self.assertEqual(response.status_code, 200)

        self.client.force_authenticate(self.candidate)

        response = self.client.get(path=api_url_to_specific_company)
        self.assertEqual(response.status_code, 200)
