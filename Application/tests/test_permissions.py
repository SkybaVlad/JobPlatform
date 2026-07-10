
from Application.tests.base import ApplicationBaseTests

class ApplicationPermissionTests(ApplicationBaseTests):
    pass

class ApplicationPermittedActionsTests(ApplicationPermissionTests):

    # Candidate can create application
    def test_candidate_can_create_application(self):
        data = {

        }
        self.client.force_login(self.candidate)
        response = self.client.post(self.api_url_to_applications_of_specific_vacancy, data=data)
        self.assertEqual(response.status_code, 201)

    # Candidate can update resume in the application
    def test_candidate_can_update_resume_in_the_application(self):
        data = {

        }
        self.client.force_login(self.candidate)
        response = self.client.patch(self.api_url_to_specific_candidate_application, data=data)
        self.assertTrue(response.status_code == 200)

    # Recruiter can update candidate application status beside Withdraw status
    def test_recruiter_can_update_candidate_application_status_beside_withdraw(self):
        data = {
            'status': 'Accepted'
        }
        self.client.force_login(self.recruiter)
        response = self.client.patch(self.api_url_to_specific_candidate_application, data=data)
        self.assertTrue(response.status_code == 200)

    # Candidate can withdraw own application
    def test_candidate_can_withdraw_own_application(self):
        data = {
            'status': 'Withdrawn'
        }
        self.client.force_login(self.candidate)
        response = self.client.patch(self.api_url_withdraw_application, data=data)
        self.assertTrue(response.status_code == 200)

    # Recruiter can check specific application
    def test_recruiter_can_check_specific_application_from_candidate(self):
        self.client.force_login(self.recruiter)
        response = self.client.get(self.api_url_to_specific_candidate_application)
        self.assertTrue(response.status_code == 200)

    # Recruiter can check all applications applied for specific vacancy
    def test_recruiter_can_check_vacancy_applications_from_candidates(self):
        self.client.force_login(self.recruiter)
        response = self.client.get(self.api_url_to_applications_of_specific_vacancy)
        self.assertTrue(response.status_code == 200)


class ApplicationNotPermittedActionsTests(ApplicationPermissionTests):

    # Candidate can not update other applications
    def test_candidate_can_not_update_other_applications(self):

        # create new candidate
        new_candidate = self.create_candidate_for_test(
            username="NewTestCandidate"
        )

        data = {
            'status': 'Accepted'
        }

        self.client.force_login(new_candidate)
        # new candidate try to modify
        response = self.client.patch(self.api_url_to_specific_candidate_application, data)
        # response error
        self.assertTrue(response.status_code == 403)

    # Candidate can not access other applications
    def test_candidate_can_not_access_other_applications(self):
        # create new candidate
        new_candidate = self.create_candidate_for_test(
            username="NewTestCandidate"
        )

        self.client.force_login(new_candidate)
        response = self.client.get(self.api_url_to_specific_candidate_application)
        self.assertTrue(response.status_code == 403)

    # Candidate can not update status (beside Withdrawn) of own application
    def test_candidate_can_not_update_status_of_own_application(self):
        data = {
            'status': 'Accepted'
        }
        self.client.force_login(self.candidate)
        response = self.client.patch(self.api_url_to_specific_candidate_application, data=data)
        self.assertTrue(response.status_code == 403)

    # Candidate can not view applications of specific vacancy
    def test_candidate_can_not_view_applications_of_specific_vacancy(self):
        self.client.force_login(self.candidate)
        response = self.client.get(self.api_url_to_applications_of_specific_vacancy)
        self.assertTrue(response.status_code == 403)

    # Recruiter can not withdraw candidate application
    def test_recruiter_can_not_withdraw_candidate_application(self):
        data = {
            'status': 'Withdrawn'
        }
        self.client.force_login(self.recruiter)
        response = self.client.patch(self.api_url_withdraw_application, data=data)
        self.assertTrue(response.status_code == 403)

    # Recruiter can not create application
    def test_recruiter_can_not_create_application(self):
        data = {}
        self.client.force_login(self.recruiter)
        response = self.client.post(self.api_url_to_applications_of_specific_vacancy, data=data)
        self.assertTrue(response.status_code == 403)

    # Recruiter can not update status of application applied for vacancy created by another recruiter
    def test_recruiter_can_not_update_status_of_application_applied_for_vacancy_that_was_created_by_another_recruiter(self):
        new_recruiter = self.create_recruiter_for_test()
        data = {
            'status': 'Accepted'
        }
        self.client.force_login(new_recruiter)
        response = self.client.patch(self.api_url_to_specific_candidate_application, data)
        self.assertTrue(response.status_code == 403)

    # Recruiter can not view applications applied for vacancy created by another recruiter
    def test_recruiter_can_not_view_applications_applied_for_vacancy_created_by_another_recruiter(self):
        new_recruiter = self.create_recruiter_for_test(
            username="NewTestRecruiter"
        )

        self.client.force_login(new_recruiter)
        response = self.client.get(self.api_url_to_applications_of_specific_vacancy)
        self.assertTrue(response.status_code == 403)