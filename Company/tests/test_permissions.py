from Company.tests.base import CompanyBaseConfig

class CompanyPermissionTests(CompanyBaseConfig):
    pass

class CompanyPermittedUserTests(CompanyPermissionTests):
    # Candidate can access companies info
    def test_candidate_can_get_companies_info(self):
        self.client.force_login(self.candidate)
        response = self.client.get(self.api_url_to_company)
        self.assertEqual(response.status_code, 200)

    # Recruiter can create company
    def test_recruiter_can_create_company(self):
        data = {
            'company_name': 'TestCompanyName',
            'description': 'TestCompanyDescription',
            'recruiter': self.recruiter
        }
        self.client.force_login(self.recruiter)
        response = self.client.post(self.api_url_to_company, data)
        self.assertEqual(response.status_code, 201)

    def test_recruiter_can_update_company_name_and_description(self):
        data = {
            'company_name': 'UpdatedTestCompanyName',
            'description': 'UpdatedTestCompanyDescription'
        }
        self.client.force_login(self.recruiter)
        response = self.client.patch(self.api_url_to_specific_company, data)
        self.assertEqual(response.status_code, 200)

    def test_recruiter_can_delete_company_info(self):
        self.client.force_login(self.recruiter)
        response = self.client.delete(self.api_url_to_specific_company)
        self.assertEqual(response.status_code, 204)

class CompanyNotPermittedUserTests(CompanyPermissionTests):

    # Candidate can not create company
    def test_candidate_can_not_create_company(self):
        self.client.force_login(self.candidate)
        response = self.client.post(self.api_url_to_company)
        self.assertEqual(response.status_code, 403)

    # Candidate can not update company info
    def test_candidate_can_not_update_company_info_posted_by_other_recruiter(self):

        data = {
            'company_name': 'UpdatedTestCompanyName',
            'description': 'UpdatedTestCompanyDescription'
        }
        self.client.force_login(self.candidate)

        response = self.client.patch(self.api_url_to_specific_company, data)
        self.assertEqual(response.status_code, 403)

        response = self.client.put(self.api_url_to_specific_company, data)
        self.assertEqual(response.status_code, 403)

    # Candidate can not delete company
    def test_candidate_can_not_delete_company_posted_by_recruiter(self):
        self.client.force_login(self.candidate)
        response = self.client.delete(self.api_url_to_specific_company)
        self.assertEqual(response.status_code, 403)

    # Recruiter can not edit company info posted by another recruiter
    def test_recruiter_can_not_edit_company_info_posted_by_other_recruiter(self):
        data = {
            'company_name': 'UpdatedTestCompanyName',
            'description': 'UpdatedTestCompanyDescription'
        }
        new_recruiter = self.create_recruiter_for_test()
        self.client.force_login(new_recruiter)

        response = self.client.patch(self.api_url_to_specific_company, data)
        self.assertEqual(response.status_code, 403)

        response = self.client.put(self.api_url_to_specific_company, data)
        self.assertEqual(response.status_code, 403)

    # Recruiter can not delete company info posted by another recruiter
    def test_recruiter_can_not_delete_company_info_posted_by_other_recruiter(self):
        new_recruiter = self.create_recruiter_for_test()
        self.client.force_login(new_recruiter)
        response = self.client.delete(self.api_url_to_specific_company)
        self.assertEqual(response.status_code, 403)