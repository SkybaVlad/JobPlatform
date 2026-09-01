import datetime

from rest_framework import status
from rest_framework.test import APITestCase

from Resume.models import Resume
from api_urls import build_api_url_to_specific_vacancy_applications, build_api_url_to_specific_vacancy_application, \
    build_api_url_to_user_specific_application, build_api_url_to_withdraw_specific_application, \
    build_api_url_to_user_applications
from tests.base import FileStorageManagerForTests, RecruiterCandidateGroupsConfiguration
from tests.helpers import (create_candidate_for_test, assign_user_to_group, create_vacancy_for_test, create_recruiter_for_test, \
    create_company_for_test, generate_simple_uploaded_pdf_file, create_resume_for_test, \
    generate_simple_uploaded_docx_file, create_application_for_test, \
    configure_basic_groups_and_assign_permissions_to_groups)
from Application.models import Application

class APITests(FileStorageManagerForTests,
              RecruiterCandidateGroupsConfiguration,
              APITestCase):
    @classmethod
    def setUpTestData(cls):
        super().setUpTestData()

        cls.company = create_company_for_test(
            recruiter=cls.recruiter
        )
        cls.vacancy = create_vacancy_for_test(
            company=cls.company,
            vacancy_name="Engineer",
            salary=10000
        )
        cls.resume = create_resume_for_test(
            candidate=cls.candidate,
            resume_file=generate_simple_uploaded_pdf_file()
        )

    def test_candidate_creates_application(self):
        application_data = {
            'resume': self.resume.id
        }

        self.client.force_authenticate(
            self.candidate
        )

        response = self.client.post(
            path=build_api_url_to_specific_vacancy_applications(
                vacancy_id=self.vacancy.id
            ),
            data=application_data,
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

        self.assertEqual(response.data['vacancy'], self.vacancy.id)
        self.assertEqual(response.data['candidate'], self.candidate.id)
        self.assertEqual(response.data['resume'], self.resume.id)
        self.assertEqual(response.data['status'], "Pending")

        application = Application.objects.get(id=response.data['id'])
        self.assertEqual(application.status, "Pending")
        self.assertEqual(application.vacancy, self.vacancy)
        self.assertEqual(application.resume, self.resume)
        self.assertEqual(application.candidate, self.candidate)

    def test_candidate_withdraws_application(self):
        application = Application.objects.create(
            vacancy=self.vacancy,
            candidate=self.candidate,
            resume=self.resume,
        )

        self.client.force_authenticate(
            self.candidate
        )

        response = self.client.patch(
            path=build_api_url_to_withdraw_specific_application(
                vacancy_id=self.vacancy.id,
                application_id=application.id
            )
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        self.assertEqual(response.data['id'], application.id)
        self.assertEqual(response.data['status'], "Withdrawn")

        application.refresh_from_db()
        self.assertEqual(application.status, "Withdrawn")

    def test_candidate_updates_application(self):
        application = Application.objects.create(
            vacancy=self.vacancy,
            candidate=self.candidate,
            resume=self.resume,
        )

        self.client.force_authenticate(
            self.candidate
        )

        new_resume = Resume.objects.create(
            resume_file= generate_simple_uploaded_docx_file(),
            candidate=self.candidate,
        )

        data = {
            'resume': new_resume.id
        }

        response = self.client.patch(
            path=build_api_url_to_user_specific_application(
                application_id=application.id,
                user_id=self.candidate.id
            ),
            data=data,
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['resume'], new_resume.id)

        application.refresh_from_db()
        self.assertEqual(application.resume, new_resume)

    def test_candidate_views_applications(self):
        first_application = Application.objects.create(
            vacancy=self.vacancy,
            candidate=self.candidate,
            resume=self.resume,
        )

        another_vacancy = create_vacancy_for_test(
            company=self.company,
            vacancy_name="Developer",
            salary=10000
        )

        second_application = Application.objects.create(
            vacancy=another_vacancy,
            candidate=self.candidate,
            resume=self.resume,
        )

        self.client.force_authenticate(
            self.candidate
        )

        response = self.client.get(
            path=build_api_url_to_user_applications(
                user_id=self.candidate.id
            )
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        expected_ids = [first_application.id, second_application.id]
        returned_ids = [application['id'] for application in response.data]

        self.assertEqual(expected_ids, returned_ids)

    def test_candidate_views_specific_application(self):
        application = Application.objects.create(
            vacancy=self.vacancy,
            candidate=self.candidate,
            resume=self.resume,
        )

        self.client.force_authenticate(
            self.candidate
        )

        response = self.client.get(
            path=build_api_url_to_user_specific_application(
                application_id=application.id,
                user_id=self.candidate.id
            )
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['id'], application.id)

    def test_recruiter_updates_application(self):
        application = Application.objects.create(
            vacancy=self.vacancy,
            candidate=self.candidate,
            resume=self.resume,
        )

        self.client.force_authenticate(
            self.recruiter
        )

        data = {
            'status': "Accepted",
        }

        response = self.client.patch(
            path=build_api_url_to_specific_vacancy_application(
                vacancy_id=self.vacancy.id,
                application_id=application.id
            ),
            data=data,
            format="json"
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        self.assertEqual(response.data['id'], application.id)
        self.assertEqual(response.data['status'], data["status"])

        application.refresh_from_db()
        self.assertEqual(application.status, data['status'])

    def test_recruiter_views_applications(self):
        first_application = create_application_for_test(
            candidate=self.candidate,
            vacancy=self.vacancy,
            resume=self.resume
        )

        new_candidate = create_candidate_for_test(
            username="NewCandidateName"
        )

        second_application = Application.objects.create(
            vacancy=self.vacancy,
            candidate=new_candidate,
            resume=self.resume,
        )

        self.client.force_authenticate(
            self.recruiter
        )

        response = self.client.get(
            path=build_api_url_to_specific_vacancy_applications(
                vacancy_id=self.vacancy.id
            )
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        expected_ids = [first_application.id, second_application.id]
        returned_ids = [application['id'] for application in response.data]

        self.assertEqual(expected_ids, returned_ids)

    def test_recruiter_views_one_specific_application(self):
        application = Application.objects.create(
            vacancy=self.vacancy,
            candidate=self.candidate,
            resume=self.resume,
        )

        self.client.force_authenticate(
            self.recruiter
        )

        response = self.client.get(
            path=build_api_url_to_specific_vacancy_application(
                vacancy_id=self.vacancy.id,
                application_id=application.id
            )
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        self.assertEqual(response.data['id'], application.id)
        self.assertEqual(response.data['vacancy'], self.vacancy.id)
        self.assertEqual(response.data['resume'], self.resume.id)
        self.assertEqual(response.data['candidate'], self.candidate.id)

    def test_default_application_status_is_pending_if_user_doesnt_provide_status(self):
        application_data = {
            'resume': self.resume.id
        }

        self.client.force_authenticate(self.candidate)

        response = self.client.post(
            path=build_api_url_to_specific_vacancy_applications(
                vacancy_id=self.vacancy.id
            ),
            data=application_data
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

        application = Application.objects.get(id=response.data['id'])
        self.assertEqual(application.status, "Pending")


class InCorrectInputByCandidateViewsTests(FileStorageManagerForTests,
                                          RecruiterCandidateGroupsConfiguration,
                                          APITestCase):

    @classmethod
    def setUpTestData(cls):
        super().setUpTestData()

        cls.company = create_company_for_test(cls.recruiter)
        cls.vacancy = create_vacancy_for_test(cls.company)

    def setUp(self):
        self.client.force_authenticate(self.candidate)

    def test_candidate_cannot_provide_any_data_for_withdrawing_application(self):

        resume = Resume.objects.create(
            candidate=self.candidate,
            resume_file=generate_simple_uploaded_pdf_file()
        )

        application = Application.objects.create(
            candidate=self.candidate,
            resume=resume,
            vacancy=self.vacancy
        )
        old_application_status = application.status

        application_data = {
            'status': "Withdrawn"
        }

        response = self.client.patch(
            path=build_api_url_to_withdraw_specific_application(
                vacancy_id=self.vacancy.id,
                application_id=application.id
            ),
            data=application_data,
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('status', response.data)

        application.refresh_from_db()
        self.assertEqual(application.status, old_application_status)

    def test_candidate_cannot_provide_another_status_except_pending(self):
        resume = Resume.objects.create(
            candidate=self.candidate,
            resume_file=generate_simple_uploaded_pdf_file()
        )

        application_data = {
            'resume': resume.id,
            'status': "Accepted"
        }

        self.client.force_authenticate(self.candidate)
        response = self.client.post(
            path=build_api_url_to_specific_vacancy_applications(
                vacancy_id=self.vacancy.id
            ),
            data=application_data
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('status', response.data)

        self.assertEqual(Application.objects.filter(candidate=self.candidate).count(), 0)

    def test_candidate_cannot_create_application_using_another_candidate_id(self):

        another_candidate = create_candidate_for_test(
            username="SecondCandidate"
        )

        candidate_resume = create_resume_for_test(
            candidate=self.candidate,
            resume_file=generate_simple_uploaded_pdf_file()
        )

        data = {
            'candidate': another_candidate.id,
            'resume': candidate_resume.id
        }

        api_url_to_specific_vacancy_applications = build_api_url_to_specific_vacancy_applications(
            vacancy_id=self.vacancy.id
        )

        response = self.client.post(
            path=api_url_to_specific_vacancy_applications,
            data=data
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

        self.assertFalse(Application.objects.filter(candidate=another_candidate).exists())
        self.assertFalse(Application.objects.filter(candidate=self.candidate).exists())

    def test_candidate_cannot_create_application_using_not_own_resume(self):

        another_candidate = create_candidate_for_test(
            username="SecondCandidate"
        )

        another_candidate_resume = create_resume_for_test(
            candidate=another_candidate,
            resume_file=generate_simple_uploaded_docx_file()
        )

        api_url_to_specific_vacancy_applications = build_api_url_to_specific_vacancy_applications(
            vacancy_id=self.vacancy.id
        )

        data = {
            'resume': another_candidate_resume.id
        }

        response = self.client.post(
            path=api_url_to_specific_vacancy_applications,
            data=data
        )

        self.assertEqual(response.status_code, 400)
        self.assertIn('resume', response.data)

        self.assertFalse(Application.objects.filter(candidate=self.candidate).exists())

    def test_candidate_cannot_apply_two_applications_for_one_vacancy(self):
        candidate_resume = create_resume_for_test(
            candidate=self.candidate,
            resume_file=generate_simple_uploaded_pdf_file()
        )

        first_application = Application.objects.create(
            candidate=self.candidate,
            vacancy=self.vacancy,
            resume=candidate_resume,
        )

        new_resume = Resume.objects.create(
            candidate=self.candidate,
            resume_file=generate_simple_uploaded_docx_file(),
        )

        data_for_second_application = {
            'resume': new_resume.id,
        }

        self.client.force_authenticate(
            self.candidate
        )

        response = self.client.post(
            path=build_api_url_to_specific_vacancy_applications(
                vacancy_id=self.vacancy.id
            ),
            data=data_for_second_application,
            format='json'
        )

        self.assertEqual(response.status_code, 400)
        print(f"response data = {response.data}")

        self.assertEqual(Application.objects.filter(candidate=self.candidate).count(), 1)
        self.assertTrue(Application.objects.filter(id=first_application.id).exists())

    def test_candidate_cannot_send_application_to_vacancy_with_expired_deadline(self):
        candidate_resume = create_resume_for_test(
            candidate=self.candidate,
            resume_file=generate_simple_uploaded_pdf_file()
        )

        vacancy = create_vacancy_for_test(
            company=self.company,
            vacancy_name="Developer",
            salary=10000
        )

        deadline = datetime.datetime.now() - datetime.timedelta(hours=1)
        vacancy.deadline = deadline
        vacancy.save()

        application_data = {
            'resume_file': candidate_resume.id
        }
        api_url_to_specific_vacancy_applications = build_api_url_to_specific_vacancy_applications(
            vacancy_id=vacancy.id
        )

        response = self.client.post(
            path=api_url_to_specific_vacancy_applications,
            data=application_data
        )

        self.assertEqual(response.status_code, 400)
        self.assertFalse(Application.objects.filter(candidate=self.candidate).exists())

    def test_candidate_sends_application_to_the_closed_vacancy(self):
        self.vacancy.status = "Closed"
        self.vacancy.save()

        candidate_resume = create_resume_for_test(
            candidate=self.candidate,
            resume_file=generate_simple_uploaded_pdf_file()
        )

        application_data = {
            'resume': candidate_resume.id
        }

        api_url_to_specific_vacancy_applications = build_api_url_to_specific_vacancy_applications(
            vacancy_id=self.vacancy.id
        )

        response = self.client.post(
            path=api_url_to_specific_vacancy_applications,
            data=application_data
        )

        self.assertEqual(response.status_code, 400)
        self.assertEqual(Application.objects.filter(candidate=self.candidate).count(), 0)

    def test_candidate_sends_application_to_the_archived_vacancy(self):
        self.vacancy.status = "Archived"
        self.vacancy.save()

        candidate_resume = create_resume_for_test(
            candidate=self.candidate,
            resume_file=generate_simple_uploaded_pdf_file()
        )

        application_data = {
            'resume': candidate_resume.id
        }

        api_url_to_specific_vacancy_applications = build_api_url_to_specific_vacancy_applications(
            vacancy_id=self.vacancy.id
        )

        response = self.client.post(
            path=api_url_to_specific_vacancy_applications,
            data=application_data
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(Application.objects.filter(candidate=self.candidate).count(), 0)

    def test_candidate_sends_application_to_the_vacancy_with_expired_deadline(self):
        self.vacancy.deadline = datetime.datetime.now(tz=datetime.timezone.utc) - datetime.timedelta(hours=1)
        self.vacancy.save()

        candidate_resume = create_resume_for_test(
            candidate=self.candidate,
            resume_file=generate_simple_uploaded_pdf_file()
        )

        application_data = {
            'resume': candidate_resume.id
        }

        api_url_to_specific_vacancy_applications = build_api_url_to_specific_vacancy_applications(
            vacancy_id=self.vacancy.id
        )

        response = self.client.post(
            path=api_url_to_specific_vacancy_applications,
            data=application_data
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(Application.objects.filter(candidate=self.candidate).count(), 0)

class InCorrectInputByRecruiterViewsTests(FileStorageManagerForTests,
                                          RecruiterCandidateGroupsConfiguration,
                                          APITestCase):

    @classmethod
    def setUpTestData(cls):
        super().setUpTestData()

        cls.company = create_company_for_test(cls.recruiter)
        cls.vacancy = create_vacancy_for_test(cls.company)
        cls.candidate_resume = create_resume_for_test(
            candidate=cls.candidate,
            resume_file=generate_simple_uploaded_pdf_file()
        )
        cls.application = create_application_for_test(
            candidate=cls.candidate,
            vacancy=cls.vacancy,
            resume=cls.candidate_resume
        )

    def setUp(self):
        self.client.force_authenticate(self.recruiter)

    def test_recruiter_cannot_update_candidate_application_data_except_status(self):
        new_vacancy = create_vacancy_for_test(
            company=self.company,
            vacancy_name="Engineer",
            salary=20000
        )

        application_data = {
            'vacancy': new_vacancy.id,
        }

        response = self.client.patch(
            path=build_api_url_to_specific_vacancy_application(
                vacancy_id=self.vacancy.id,
                application_id=self.application.id
            ),
            data=application_data,
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('vacancy', response.data)

        self.application.refresh_from_db()
        self.assertEqual(self.application.vacancy_id, self.vacancy.id)

    def test_recruiter_cannot_set_unallowed_status_to_application(self):
        old_application_status = self.application.status
        data = {
            'status': 'Withdrawn'
        }

        response = self.client.patch(
            path=build_api_url_to_specific_vacancy_application(
                vacancy_id=self.vacancy.id,
                application_id=self.application.id
            ),
            data=data
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('status', response.data)

        self.application.refresh_from_db()
        self.assertEqual(self.application.status, old_application_status)

class CandidateWithdrawApplicationViewTests(FileStorageManagerForTests,
                                          RecruiterCandidateGroupsConfiguration,
                                          APITestCase):

    @classmethod
    def setUpTestData(cls):
        super().setUpTestData()
        
        cls.company = create_company_for_test(cls.recruiter)
        cls.vacancy = create_vacancy_for_test(cls.company)
        cls.resume_pdf_file = generate_simple_uploaded_pdf_file()
        cls.candidate_resume = create_resume_for_test(
            candidate=cls.candidate,
            resume_file=cls.resume_pdf_file
        )
        cls.application = create_application_for_test(
            candidate=cls.candidate,
            vacancy=cls.vacancy,
            resume=cls.candidate_resume,
            status="Withdrawn"
        )

    def setUp(self):
        self.client.force_authenticate(self.candidate)

    def test_candidate_can_access_withdrawn_application(self):
        api_url_to_user_specific_application = build_api_url_to_user_specific_application(
            application_id=self.application.id,
            user_id=self.candidate.id
        )

        response = self.client.get(
            path=api_url_to_user_specific_application
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        self.assertEqual(response.data.get('id'), self.application.id)
        self.assertEqual(response.data.get('status'), "Withdrawn")
        self.assertEqual(response.data.get('vacancy'), self.vacancy.id)
        self.assertEqual(response.data.get('candidate'), self.candidate.id)
        self.assertEqual(response.data.get('resume'), self.candidate_resume.id)

    def test_candidate_cannot_change_withdrawn_application(self):
        data = {
            'status': "Accepted",
        }
        old_application_status = self.application.status

        api_url_to_withdraw_application = build_api_url_to_user_specific_application(
            application_id=self.application.id,
            user_id=self.candidate.id
        )

        response = self.client.patch(
            path=api_url_to_withdraw_application,
            data=data
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('non_field_error', response.data)

        self.application.refresh_from_db()
        self.assertEqual(self.application.status, old_application_status)

class RecruiterWithdrawnApplicationViewsTests(FileStorageManagerForTests,
                                          RecruiterCandidateGroupsConfiguration,
                                          APITestCase):

    @classmethod
    def setUpTestData(cls):
        super().setUpTestData()
        
        cls.company = create_company_for_test(cls.recruiter)
        cls.vacancy = create_vacancy_for_test(cls.company)
        cls.resume_pdf_file = generate_simple_uploaded_pdf_file()
        cls.candidate_resume = create_resume_for_test(
            candidate=cls.candidate,
            resume_file=cls.resume_pdf_file
        )
        cls.candidate_application = create_application_for_test(
            candidate=cls.candidate,
            vacancy=cls.vacancy,
            resume=cls.candidate_resume,
            status="Withdrawn"
        )

    def setUp(self):
        self.client.force_authenticate(self.recruiter)

    def test_recruiter_can_view_withdrawn_application(self):
        api_url_to_specific_vacancy_application = build_api_url_to_specific_vacancy_application(
            vacancy_id=self.vacancy.id,
            application_id=self.candidate_application.id
        )

        response = self.client.get(
            path=api_url_to_specific_vacancy_application
        )

        self.assertEqual(response.status_code, 200)

        self.assertEqual(response.data['status'], "Withdrawn")
        self.assertEqual(response.data['vacancy'], self.candidate_application.vacancy.id)
        self.assertEqual(response.data['candidate'], self.candidate_application.candidate.id)
        self.assertEqual(response.data['resume'], self.candidate_application.resume.id)

    def test_recruiter_cannot_change_status_of_withdrawn_application(self):
        api_url_to_specific_vacancy_application = build_api_url_to_specific_vacancy_application(
            vacancy_id=self.vacancy.id,
            application_id=self.candidate_application.id
        )

        data = {
            'status': "Accepted",
        }

        response = self.client.patch(
            path=api_url_to_specific_vacancy_application,
            data=data
        )

        self.assertEqual(response.status_code, 400)
        self.assertIn('non_field_error', response.data)

        self.candidate_application.refresh_from_db()
        self.assertEqual(self.candidate_application.status, "Withdrawn")

class ApplicationFiltersTests(FileStorageManagerForTests,
                                          APITestCase):

    @classmethod
    def setUpTestData(cls):
        configure_basic_groups_and_assign_permissions_to_groups()
        cls.recruiter = create_recruiter_for_test()
        assign_user_to_group(cls.recruiter, "Recruiter")

        cls.company = create_company_for_test(cls.recruiter)
        cls.vacancy = create_vacancy_for_test(cls.company)

    def setUp(self):
        self.first_candidate = create_candidate_for_test(
            username="FirstCandidate"
        )
        assign_user_to_group(self.first_candidate, "Candidate")

        self.second_candidate = create_candidate_for_test(
            username="SecondCandidate"
        )
        assign_user_to_group(self.second_candidate, "Candidate")

        self.third_candidate = create_candidate_for_test(
            username="ThirdCandidate"
        )
        assign_user_to_group(self.third_candidate, "Candidate")

        pdf_file = generate_simple_uploaded_pdf_file()
        self.first_resume = create_resume_for_test(
            candidate=self.first_candidate,
            resume_file=pdf_file
        )
        self.second_resume = create_resume_for_test(
            candidate=self.second_candidate,
            resume_file=pdf_file
        )
        self.third_resume = create_resume_for_test(
            candidate=self.third_candidate,
            resume_file=pdf_file
        )

        self.first_candidate_withdrawn_application = Application.objects.create(
            candidate=self.first_candidate,
            vacancy=self.vacancy,
            resume=self.first_resume,
            status="Withdrawn"
        )

        self.second_candidate_pending_application = Application.objects.create(
            candidate=self.second_candidate,
            vacancy=self.vacancy,
            resume=self.second_resume,
            status="Pending"
        )

        self.third_candidate_pending_application = Application.objects.create(
            candidate=self.third_candidate,
            vacancy=self.vacancy,
            resume=self.third_resume,
            status="Pending"
        )

    def test_recruiter_can_filter_by_application_status(self):
        api_url_to_specific_vacancy_applications = build_api_url_to_specific_vacancy_applications(
            vacancy_id=self.vacancy.id
        )
        query_params = {
            'status': 'Withdrawn'
        }

        self.client.force_authenticate(self.recruiter)

        response = self.client.get(
            path=api_url_to_specific_vacancy_applications,
            query_params=query_params
        )

        self.assertEqual(response.status_code, 200)

        expected_ids = [self.first_candidate_withdrawn_application.id]
        returned_ids = [application['id'] for application in response.data]

        self.assertEqual(expected_ids, returned_ids)

    def test_recruiter_can_filter_by_candidate_id(self):
        api_url_to_specific_vacancy_applications = build_api_url_to_specific_vacancy_applications(
            vacancy_id=self.vacancy.id
        )
        query_params = {
            'candidate':self.third_candidate.id
        }

        self.client.force_authenticate(self.recruiter)

        response = self.client.get(
            path=api_url_to_specific_vacancy_applications,
            query_params=query_params
        )

        expected_ids = [self.third_candidate_pending_application.id]
        returned_ids = [application['id'] for application in response.data]

        self.assertEqual(expected_ids, returned_ids)