from django.urls import reverse
from base import CompanyBaseConfig

class CompanyAuthTests(CompanyBaseConfig):
    pass

class CompanyAuthenticatedUserTests(CompanyAuthTests):
    # access API as authenticated user

    def test_get_companies_for_authenticated_user(self):
        self.client.force_login(self.candidate)
        response = self.client.get(self.api_url_to_company)
        self.assertEqual(response.status_code, 200)

    def test_post_specific_company_for_authenticated_user(self):
        self.client.force_login(self.candidate)
        response = self.client.post(
            self.api_url_to_company)
        self.assertEqual(response.status_code, 201)

    def test_get_specific_company_for_authenticated_user(self):
        self.client.force_login(self.candidate)
        response = self.client.get(self.api_url_to_specific_company)
        self.assertEqual(response.status_code, 200)


class CompanyUnAuthenticatedUserTests(CompanyAuthTests):

    def test_get_companies_for_unauthenticated_user(self):
        response = self.client.get(self.api_url_to_company)
        self.assertRedirects(response, expected_url=reverse('login', query={'next':self.api_url_to_company}),status_code=302,target_status_code=200)

    def test_post_specific_company_for_unauthenticated_user(self):
        response = self.client.post(
            self.api_url_to_company)
        self.assertRedirects(response, expected_url=reverse('login', query={'next':self.api_url_to_company}),status_code=302,target_status_code=201)

    def test_get_specific_company_for_unauthenticated_user(self):
        response = self.client.get(self.api_url_to_specific_company)
        self.assertRedirects(response, expected_url=reverse('login', query={'next':self.api_url_to_specific_company}),status_code=302,target_status_code=200)