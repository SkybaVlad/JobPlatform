from rest_framework import status
from rest_framework.test import APITestCase

from Application.models import Application
from api_urls import (build_api_url_to_specific_vacancy_applications, build_api_url_to_specific_vacancy_application,
                      build_api_url_to_withdraw_specific_application,
                      build_api_url_to_user_applications,
                      build_api_url_to_user_specific_application)
from tests.base import FileStorageManagerForTests, RecruiterCandidateGroupsConfiguration
from tests.helpers import create_recruiter_for_test, create_candidate_for_test, create_company_for_test, \
    create_vacancy_for_test, create_resume_for_test, create_application_for_test, \
    generate_simple_uploaded_pdf_file, assign_user_to_group


class CommonData(RecruiterCandidateGroupsConfiguration):
    @classmethod
    def setUpTestData(cls):
        super().setUpTestData()

        cls.company = create_company_for_test(cls.recruiter)
        cls.vacancy = create_vacancy_for_test(cls.company)
        cls.resume_pdf_file = generate_simple_uploaded_pdf_file()
        cls.resume = create_resume_for_test(cls.candidate, cls.resume_pdf_file)


class ApplicationPermittedActionsTests(FileStorageManagerForTests,
                                       CommonData,
                                      APITestCase):

    # Candidate can create application
    def test_candidate_can_create_application(self):
        application_data = {
            'resume':self.resume.id,
        }
        api_url_to_specific_vacancy_applications = build_api_url_to_specific_vacancy_applications(self.vacancy.id)

        self.client.force_authenticate(self.candidate)
        response = self.client.post(path=api_url_to_specific_vacancy_applications, data=application_data)

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(Application.objects.filter(vacancy=self.vacancy).exists())

        self.assertEqual(response.data['vacancy'], self.vacancy.id)
        self.assertEqual(response.data['resume'], self.resume.id)
        self.assertEqual(response.data['status'], "Pending")
        self.assertEqual(response.data['candidate'], self.candidate.id)

        application = Application.objects.get(id=response.data['id'])
        self.assertEqual(application.resume, self.resume)
        self.assertEqual(application.vacancy, self.vacancy)
        self.assertEqual(application.candidate, self.candidate)
        self.assertEqual(application.status, "Pending")

    # Recruiter can change application status
    def test_recruiter_can_update_application_status(self):

        application = create_application_for_test(candidate=self.candidate,
                                                  vacancy=self.vacancy,
                                                  resume=self.resume,
                                                  status="Pending")

        api_url_to_specific_vacancy_application = build_api_url_to_specific_vacancy_application(
            vacancy_id=self.vacancy.id,
            application_id=application.id
        )
        application_data = {
            'status': "Accepted"
        }

        self.client.force_authenticate(self.recruiter)

        response = self.client.patch(
            path=api_url_to_specific_vacancy_application,
            data=application_data
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['status'], application_data['status'])

        application.refresh_from_db()
        self.assertEqual(application.status, application_data['status'])

    # Candidate can withdraw own application
    def test_candidate_can_withdraw_own_application(self):
        application = create_application_for_test(candidate=self.candidate,
                                                  vacancy=self.vacancy,
                                                  resume=self.resume)

        api_url_to_withdraw_specific_application = build_api_url_to_withdraw_specific_application(
            vacancy_id=self.vacancy.id,
            application_id=application.id
        )

        self.client.force_authenticate(self.candidate)
        response = self.client.patch(
            path=api_url_to_withdraw_specific_application,
            data={}
        )

        self.assertEqual(response.status_code,status.HTTP_200_OK)
        self.assertTrue(Application.objects.filter(status="Withdrawn").exists())

    # Recruiter can check specific application
    def test_recruiter_can_view_specific_application_from_candidate(self):
        application = create_application_for_test(candidate=self.candidate,
                                                  vacancy=self.vacancy,
                                                  resume=self.resume)
        api_url_to_specific_vacancy_application = build_api_url_to_specific_vacancy_application(
            vacancy_id=self.vacancy.id,
            application_id=application.id
        )
        self.client.force_authenticate(self.recruiter)
        response = self.client.get(path=api_url_to_specific_vacancy_application)

        self.assertEqual(response.status_code,status.HTTP_200_OK)
        self.assertEqual(response.data['id'], application.id)
        self.assertEqual(response.data['status'], application.status)
        self.assertEqual(response.data['vacancy'], application.vacancy.id)
        self.assertEqual(response.data['candidate'], application.candidate.id)
        self.assertEqual(response.data['resume'], application.resume.id)

    # Recruiter can check all applications applied for specific vacancy
    def test_recruiter_can_view_vacancy_applications_from_candidates(self):
        api_url_to_specific_vacancy_applications = build_api_url_to_specific_vacancy_applications(
            vacancy_id=self.vacancy.id
        )
        self.client.force_authenticate(self.recruiter)

        response = self.client.get(path=api_url_to_specific_vacancy_applications)

        self.assertEqual(response.status_code,status.HTTP_200_OK)

class ApplicationNotPermittedActionsTests(FileStorageManagerForTests,
                                       CommonData,
                                      APITestCase):

    def test_candidate_cannot_update_another_application(self):

        application = create_application_for_test(
            candidate=self.candidate,
            vacancy=self.vacancy,
            resume=self.resume
        )
        application_data = {
            'status': "Accepted"
        }
        old_application_status = application.status

        new_candidate = create_candidate_for_test(
            username="NewTestCandidate"
        )
        assign_user_to_group(new_candidate, group_name="Candidate")

        api_url_to_user_specific_application = build_api_url_to_user_specific_application(
            application_id=application.id,
            user_id=self.candidate.id
        )

        self.client.force_authenticate(new_candidate)

        response = self.client.patch(
            path=api_url_to_user_specific_application,
            data=application_data
        )

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        self.assertIn('detail', response.data)

        application.refresh_from_db()
        self.assertEqual(application.status, old_application_status)

    def test_candidate_cannot_withdraw_not_own_application(self):
        application = create_application_for_test(
            candidate=self.candidate,
            vacancy=self.vacancy,
            resume=self.resume,
            status="Pending"
        )

        new_candidate = create_candidate_for_test(
            username="NewTestCandidate"
        )
        assign_user_to_group(new_candidate, group_name="Candidate")

        self.client.force_authenticate(new_candidate)

        response = self.client.patch(
            path=build_api_url_to_withdraw_specific_application(
                vacancy_id=self.vacancy.id,
                application_id=application.id
            )
        )

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        self.assertIn('detail', response.data)

    # Candidate can not access other applications
    def test_candidate_cannot_view_applications_of_another_user(self):
        new_candidate = create_candidate_for_test(
            username="NewTestCandidate"
        )
        assign_user_to_group(new_candidate, group_name="Candidate")

        api_url_to_user_applications = build_api_url_to_user_applications(
            user_id=self.candidate.id
        )
        self.client.force_authenticate(new_candidate)

        response = self.client.get(path=api_url_to_user_applications)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_candidate_cannot_view_another_candidate_specific_application(self):
        application = create_application_for_test(
            candidate=self.candidate,
            vacancy=self.vacancy,
            resume=self.resume,
            status="Pending"
        )

        new_candidate = create_candidate_for_test(
            username="NewTestCandidate"
        )
        assign_user_to_group(new_candidate, group_name="Candidate")

        self.client.force_authenticate(new_candidate)

        response = self.client.get(
            path=build_api_url_to_user_specific_application(
                application_id=application.id,
                user_id=self.candidate.id
            )
        )

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        self.assertIn('detail', response.data)

    # Candidate can not update status (beside Withdrawn) of own application
    def test_candidate_cannot_set_status_that_recruiter_can(self):
        application = create_application_for_test(
            candidate=self.candidate,
            vacancy=self.vacancy,
            resume=self.resume,
            status="Pending"
        )
        old_application_status = application.status

        api_url_to_user_specific_application = build_api_url_to_user_specific_application(
            application_id=application.id,
            user_id=self.candidate.id
        )
        self.client.force_authenticate(self.candidate)

        data = {
            'status': None
        }

        statuses = ["Reviewed", "Interviewed", "Accepted", "Rejected"]

        for status_of_application in statuses:

            data['status'] = status_of_application
            response = self.client.patch(path=api_url_to_user_specific_application, data=data)

            self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
            application.refresh_from_db()
            self.assertEqual(application.status, old_application_status)

    # Candidate can not view applications of specific vacancy
    def test_candidate_cannot_view_applications_of_specific_vacancy(self):
        self.client.force_authenticate(self.candidate)
        api_url_to_specific_vacancy_applications = build_api_url_to_specific_vacancy_applications(
            vacancy_id=self.vacancy.id
        )

        response = self.client.get(path=api_url_to_specific_vacancy_applications)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_candidate_cannot_view_specific_application_of_specific_vacancy(self):
        application = create_application_for_test(
            candidate=self.candidate,
            vacancy=self.vacancy,
            resume=self.resume,
            status="Pending"
        )

        self.client.force_authenticate(self.candidate)

        response = self.client.get(
            path=build_api_url_to_specific_vacancy_application(
                vacancy_id=self.vacancy.id,
                application_id=application.id
            )
        )

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        self.assertIn('detail', response.data)

    # Recruiter can not withdraw candidate application
    def test_recruiter_cannot_withdraw_candidate_application(self):
        application = create_application_for_test(
            candidate=self.candidate,
            vacancy=self.vacancy,
            resume=self.resume,
            status="Pending"
        )
        old_application_status = application.status
        data = {
            'status': 'Withdrawn'
        }
        api_url_to_withdraw_specific_application = build_api_url_to_withdraw_specific_application(
            vacancy_id=self.vacancy.id,
            application_id=application.id
        )
        self.client.force_authenticate(self.recruiter)
        response = self.client.patch(path=api_url_to_withdraw_specific_application, data=data)

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        application.refresh_from_db()
        self.assertEqual(application.status, old_application_status)

    # Recruiter can not create application
    def test_recruiter_cannot_create_application(self):
        self.client.force_authenticate(self.recruiter)

        api_url_to_specific_vacancy_applications = build_api_url_to_specific_vacancy_applications(
            vacancy_id=self.vacancy.id,
        )

        response = self.client.post(path=api_url_to_specific_vacancy_applications, data={})

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        self.assertEqual(Application.objects.filter(candidate=self.recruiter).count(), 0)

    # Recruiter can not update status of application applied for vacancy created by another recruiter
    def test_recruiter_cannot_update_application_status_applied_for_vacancy_created_by_another_recruiter(self):
        application = create_application_for_test(
            candidate=self.candidate,
            vacancy=self.vacancy,
            resume=self.resume,
            status="Pending"
        )
        old_application_status = application.status

        new_recruiter = create_recruiter_for_test(
            username="NewTestRecruiterName"
        )
        assign_user_to_group(new_recruiter, group_name="Recruiter")

        api_url_to_specific_vacancy_application = build_api_url_to_specific_vacancy_application(
            vacancy_id=self.vacancy.id,
            application_id=application.id
        )
        self.client.force_authenticate(new_recruiter)

        response = self.client.patch(
            path=api_url_to_specific_vacancy_application,
            data={
                'status': 'Accepted'
            }
        )

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        application.refresh_from_db()
        self.assertEqual(application.status, old_application_status)


    # Recruiter can not view applications applied for vacancy created by another recruiter
    def test_recruiter_cannot_view_applications_applied_for_vacancy_created_by_another_recruiter(self):
        new_recruiter = create_recruiter_for_test(
            username="NewTestRecruiter"
        )
        assign_user_to_group(new_recruiter, group_name="Recruiter")

        self.client.force_authenticate(new_recruiter)
        api_url_to_specific_vacancy_applications = build_api_url_to_specific_vacancy_applications(
            vacancy_id=self.vacancy.id
        )

        response = self.client.get(path=api_url_to_specific_vacancy_applications)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_recruiter_cannot_view_candidates_applications(self):
        self.client.force_authenticate(self.recruiter)

        response = self.client.get(
            path=build_api_url_to_user_applications(
                user_id=self.candidate.id
            )
        )

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        self.assertIn('detail', response.data)

    def test_recruiter_cannot_view_specific_candidate_application(self):
        application = create_application_for_test(
            candidate=self.candidate,
            vacancy=self.vacancy,
            resume=self.resume,
            status="Pending"
        )

        self.client.force_authenticate(self.recruiter)

        response = self.client.get(
            path=build_api_url_to_user_specific_application(
                application_id=application.id,
                user_id=self.candidate.id
            )
        )

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        self.assertIn('detail', response.data)