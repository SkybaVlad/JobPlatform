from Company.tests.base import CompanyBaseConfig

class CompanyViewsTests(CompanyBaseConfig):
    pass


class Tests(CompanyViewsTests):
    def test_candidate_access_company(self):
        self.client.force_login(self.candidate)

        response = self.client.get(self.api_url_to_company)

        self.assertEqual(response.status_code, 200)
        # only 1 object exist created in setUpClass
        self.assertEqual(len(response.json()), 1)

        response = self.client.get(self.api_url_to_specific_company)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(self.company.id, response.json().get('id'))

    def test_candidate_access_removed_company_by_recruiter(self):
        self.client.force_login(self.recruiter)

        # delete company from test db (transaction)
        response = self.client.delete(self.api_url_to_specific_company)
        self.assertEqual(response.status_code, 204)

        self.client.force_login(self.candidate)

        response = self.client.get(self.api_url_to_specific_company)
        # 404 - not exist
        self.assertEqual(response.status_code, 404)

    def test_recruiter_create_and_candidate_access_it(self):
        self.client.force_login(self.recruiter)
        test_data = {
            'company_name':'NewTestCompany',
            'description': '',
            'recruiter': self.recruiter
        }

        # create new company
        response = self.client.post(self.api_url_to_company, data=test_data)
        created_company_id = response.json()['id']

        self.client.force_login(self.candidate)

        # candidate access list of companies
        self.client.get(self.api_url_to_company)
        self.assertIn(created_company_id, map(lambda company_dict: company_dict['id'],response.json()))

        # candidate access created company
        response = self.client.get(self.build_api_url_to_specific_company(created_company_id))
        self.assertEqual(response.status_code, 200)
        self.assertIn(('id', 'company_name', 'description', 'recruiter'), response.json())

    def test_recruiter_update_company_and_candidate_access_it(self):
        self.client.force_login(self.recruiter)
        data = {
            'company_name': 'UpdatedCompanyName'
        }

        # update name
        response = self.client.patch(self.api_url_to_specific_company, data=data)
        self.assertEqual(response.status_code, 200)

        self.client.force_login(self.candidate)
        response = self.client.get(self.api_url_to_specific_company)

        # check whether we got updated name
        self.assertEqual(response.json()['company_name'], data['company_name'])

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