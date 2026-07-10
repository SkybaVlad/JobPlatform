from Company.tests.base import CompanyBaseConfig

class CompanyViewsTests(CompanyBaseConfig):
    def test_candidate_access_companies(self):
        self.client.force_login(self.candidate)
        response = self.client.get(self.api_url_to_company)
        self.assertEqual(response.status_code, 200)
        self.assertTrue(len(response.json()) == 1)

    def test_candidate_access_specific_company(self):
        self.client.force_login(self.candidate)
        response = self.client.get(self.api_url_to_specific_company)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(self.company.id, response.json().get('id'))

    def test_recruiter_create_company(self):
        recruiter = self.create_recruiter_for_test(username="NewTestRecruiter")
        data = {
            'company_name': 'NewCompanyName',
            'description': 'NewCompanyDescription',
            'recruiter': recruiter
        }
        self.client.force_login(recruiter)
        response = self.client.post(self.api_url_to_company, data)
        self.assertEqual(response.status_code, 201)

    def test_recruiter_update_company(self):
        data = {
            'company_name': 'UpdatedCompanyName',
            'description': 'UpdatedCompanyDescription'
        }
        self.client.force_login(self.recruiter)
        response = self.client.patch(self.api_url_to_specific_company, data)
        self.assertEqual(response.status_code, 200)

    def test_recruiter_delete_company(self):
        self.client.force_login(self.recruiter)
        response = self.client.delete(self.api_url_to_specific_company)
        self.assertEqual(response.status_code, 204)

    def test_candidate_access_non_existing_company(self):
        pass

    def test_recruiter_update_non_existing_company(self):
        pass

    def test_recruiter_delete_non_existing_company(self):
        pass

class NotAllowedMethodsTests(CompanyViewsTests):
    def test_put(self):
        response = self.client.put(self.api_url_to_company)
        self.assertEqual(response.status_code, 405)

    def test_patch(self):
        response = self.client.patch(self.api_url_to_company)
        self.assertEqual(response.status_code, 405)

    def test_delete(self):
        response = self.client.delete(self.api_url_to_company)
        self.assertEqual(response.status_code, 405)

    def test_post_for_specific_company(self):
        response = self.client.post(self.api_url_to_specific_company)
        self.assertEqual(response.status_code, 405)