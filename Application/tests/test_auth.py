from Application.tests.base import ApplicationBaseTests


class ApplicationLoggedInCandidateAccessTests(ApplicationBaseTests):
    def setUp(self):
        self.client.force_login(self.candidate)

    def test_logged_in_candidate_try_create_application(self):
        data = {

        }
        response = self.client.post(self.api_url_to_applications_of_specific_vacancy, data=data)
        self.assertEqual(response.status_code, 201)

    def test_logged_in_candidate_try_view_own_applications(self):
        response = self.client.get(self.api_url_to_all_candidate_applications)
        self.assertEqual(response.status_code, 200)

    def test_logged_in_candidate_update_own_applications(self):
        pass

    def test_logged_in_candidate_withdraw_own_application(self):
        data = {
            'status': 'Withdrawn'
        }
        response = self.client.patch(self.api_url_withdraw_application, data=data)
        self.assertEqual(response.status_code, 200)

    def test_logged_in_candidate_try_view_own_application_for_specific_vacancy(self):
        response = self.client.get(self.api_url_to_specific_candidate_application)
        self.assertEqual(response.status_code, 200)


class ApplicationLoggedInRecruiterAccessTests(ApplicationBaseTests):

    def setUp(self):
        self.client.force_login(self.recruiter)

    def test_logged_in_recruiter_try_update_status_of_specific_application(self):
        data = {
            'status': 'Approved'
        }
        response = self.client.patch(self.api_url_to_specific_candidate_application, data=data)
        self.assertEqual(response.status_code, 200)

    def test_logged_in_recruiter_try_view_all_application_of_specific_vacancy(self):
        response = self.client.get(self.api_url_to_applications_of_specific_vacancy)
        self.assertEqual(response.status_code, 200)


class ApplicationLogoutAccessTests(ApplicationBaseTests):

    def test_logged_out_candidate_try_create_application(self):
        response = self.client.post(self.api_url_to_applications_of_specific_vacancy, data={})
        self.assertEqual(response.status_code, 401)

    def test_logged_out_candidate_try_view_own_applications(self):
        response = self.client.post(self.api_url_to_all_candidate_applications)
        self.assertEqual(response.status_code, 401)

    def test_logged_out_candidate_try_view_detail_of_own_application_for_specific_vacancy(self):
        response = self.client.post(self.api_url_to_specific_candidate_application)
        self.assertEqual(response.status_code, 401)

    def test_logged_out_recruiter_try_update_status_of_specific_application(self):
        response = self.client.patch(self.api_url_to_specific_candidate_application, data={})
        self.assertEqual(response.status_code, 401)

        response = self.client.put(self.api_url_to_specific_candidate_application, data={})
        self.assertEqual(response.status_code, 401)

    def test_logged_out_recruiter_try_view_all_applications_for_vacancy(self):
        response = self.client.get(self.api_url_to_applications_of_specific_vacancy)
        self.assertEqual(response.status_code, 401)