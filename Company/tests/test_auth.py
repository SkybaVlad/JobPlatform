from django.urls import reverse
from Company.tests.base import CompanyBaseConfig

class CompanyAuthTests(CompanyBaseConfig):
    pass

class CompanyLoggedInUserTests(CompanyAuthTests):
    # access API as authenticated user

    def test_get_companies_for_authenticated_candidate(self):
        self.client.force_login(self.candidate)
        response = self.client.get(self.api_url_to_company)
        self.assertEqual(response.status_code, 200)

    def test_get_specific_company_for_authenticated_candidate(self):
        self.client.force_login(self.candidate)
        response = self.client.get(self.api_url_to_specific_company)
        self.assertEqual(response.status_code, 200)

    def test_create_company_for_authenticated_recruiter(self):
        data = {
            'company_name': 'NewCompanyName',
            'description': 'NewCompanyDescription',
            'recruiter': self.recruiter
        }
        self.client.force_login(self.recruiter)

        response = self.client.post(self.api_url_to_company, data)
        self.assertEqual(response.status_code, 201)

    def test_update_specific_company_for_authenticated_recruiter(self):
        data = {
            'company_name': 'UpdatedCompanyName',
            'description': 'UpdatedCompanyDescription',
        }
        self.client.force_login(self.recruiter)
        response = self.client.patch(self.api_url_to_specific_company, data)
        self.assertEqual(response.status_code, 200)

    def test_delete_specific_company_for_authenticated_recruiter(self):
        self.client.force_login(self.recruiter)
        response = self.client.delete(self.api_url_to_specific_company)
        self.assertEqual(response.status_code, 204)


class CompanyLoggedOutUserAccessTests(CompanyAuthTests):

    # Try access api without log in

    def test_get_companies_for_unauthenticated_candidate(self):
        expected_url_to_company = reverse('login', query={'next': self.api_url_to_company})
        response = self.client.get(self.api_url_to_company)
        self.assertRedirects(response, expected_url=expected_url_to_company,status_code=302, target_status_code=200)

    def test_get_specific_company_for_unauthenticated_candidate(self):
        expected_url_to_specific_company = reverse('login', query={'next':self.api_url_to_specific_company})
        response = self.client.get(self.api_url_to_specific_company)
        self.assertRedirects(response, expected_url=expected_url_to_specific_company,status_code=302, target_status_code=200)

    def test_create_specific_company_for_unauthenticated_recruiter(self):
        expected_url_to_company = reverse('login', query={'next': self.api_url_to_company})
        response = self.client.post(self.api_url_to_company)
        self.assertRedirects(response, expected_url=expected_url_to_company,status_code=302,target_status_code=200)

    def test_update_specific_company_for_unauthenticated_recruiter(self):
        expected_url_to_specific_company = reverse('login', query={'next':self.api_url_to_specific_company})

        response = self.client.patch(self.api_url_to_specific_company)
        self.assertRedirects(response, expected_url=expected_url_to_specific_company,status_code=302,target_status_code=200)

        response = self.client.put(self.api_url_to_specific_company)
        self.assertRedirects(response, expected_url=expected_url_to_specific_company,status_code=302,target_status_code=200)

    def test_delete_specific_company_for_unauthenticated_recruiter(self):
        expected_url_to_specific_company = reverse('login', query={'next':self.api_url_to_specific_company})
        response = self.client.delete(self.api_url_to_specific_company)
        self.assertRedirects(response, expected_url=expected_url_to_specific_company,status_code=302,target_status_code=200)
