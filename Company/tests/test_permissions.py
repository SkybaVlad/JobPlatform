from Company.tests.base import CompanyBaseConfig

class CompanyPermissionTests(CompanyBaseConfig):
    pass

class CompanyPermittedUserTests(CompanyPermissionTests):
    # candidate must be able to access info about all companies

    def test_get_companies_for_candidate(self):
        self.client.force_login(self.candidate)
        response = self.client.get(self.api_url_to_company)
        self.assertEqual(response.status_code, 200)

class CompanyNotPermittedUserTests(CompanyPermissionTests):
    # candidate must not be able to create/update/delete company (only recruiter)

    def test_post_company_for_candidate(self):
        self.client.force_login(self.candidate)
        response = self.client.post(self.api_url_to_company)
        self.assertEqual(response.status_code, 403)

    def test_patch_company_for_candidate(self):
        self.client.force_login(self.candidate)
        response = self.client.patch(self.api_url_to_specific_company)
        self.assertEqual(response.status_code, 403)

    def test_put_company_for_candidate(self):
        self.client.force_login(self.candidate)
        response = self.client.put(self.api_url_to_specific_company)
        self.assertEqual(response.status_code, 403)

    def test_delete_company_for_candidate(self):
        self.client.force_login(self.candidate)
        response = self.client.delete(self.api_url_to_specific_company)
        self.assertEqual(response.status_code, 403)
