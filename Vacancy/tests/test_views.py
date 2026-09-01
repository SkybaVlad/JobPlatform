import datetime
from rest_framework.test import APITestCase

from Vacancy.models import Vacancy
from api_urls import build_api_url_to_specific_vacancy, build_api_url_to_vacancies
from tests.helpers import create_recruiter_for_test, create_company_for_test, \
    create_vacancy_for_test, configure_basic_groups_and_assign_permissions_to_groups, assign_user_to_group
from tests.base import RecruiterCandidateGroupsConfiguration


class CandidateVacancyViewsTests(RecruiterCandidateGroupsConfiguration):
    api_url_to_vacancies = build_api_url_to_vacancies()

    @classmethod
    def setUpTestData(cls):
        super().setUpTestData()
        cls.company = create_company_for_test(cls.recruiter,
                                              company_name="TestCompany",
                                              description="Test Company Description")

    def setUp(self):
        self.client.force_authenticate(self.candidate)

    def test_candidate_can_view_only_published_vacancies(self):
        first_published_vacancy = create_vacancy_for_test(company=self.company,
                                                          vacancy_name="Developer",
                                                          description="VacancyTestDescription",
                                                          salary=None,
                                                          status="Published",
                                                          deadline=None)

        second_published_vacancy = create_vacancy_for_test(company=self.company,
                                                           vacancy_name="Engineer",
                                                           description="VacancyTestDescription",
                                                           salary=None,
                                                           status="Published",
                                                           deadline=None)

        third_archived_vacancy = create_vacancy_for_test(company=self.company,
                                                         vacancy_name="Tester",
                                                         description="VacancyTestDescription",
                                                         salary=None,
                                                         status="Archived",
                                                         deadline=None)

        response = self.client.get(path=self.api_url_to_vacancies)

        self.assertEqual(response.status_code, 200)

        returned_ids = {d['id'] for d in response.data}
        expected_ids = {first_published_vacancy.id, second_published_vacancy.id}

        self.assertEqual(returned_ids, expected_ids)

    def test_candidate_can_view_specific_published_vacancy(self):
        published_vacancy = create_vacancy_for_test(company=self.company,
                                                    vacancy_name="Developer",
                                                    description="VacancyTestDescription",
                                                    salary=None,
                                                    status="Published",
                                                    deadline=None)

        response = self.client.get(path=build_api_url_to_specific_vacancy(vacancy_id=published_vacancy.id))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["id"], published_vacancy.id)
        self.assertEqual(response.data["status"], "Published")
        self.assertEqual(response.data["company"], published_vacancy.company.id)
        self.assertEqual(response.data["vacancy_name"], published_vacancy.vacancy_name)
        self.assertEqual(response.data["description"], published_vacancy.description)
        self.assertEqual(response.data["salary"], published_vacancy.salary)
        self.assertEqual(response.data['deadline'], published_vacancy.deadline)

    def test_candidate_cant_view_archived_vacancy(self):
        archived_vacancy = create_vacancy_for_test(
            company=self.company,
            vacancy_name="Developer",
            description="VacancyTestDescription",
            salary=None,
            status="Archived",
            deadline=None
        )
        api_url_to_specific_vacancy = build_api_url_to_specific_vacancy(archived_vacancy.id)
        response = self.client.get(path=api_url_to_specific_vacancy)

        self.assertEqual(response.status_code, 404)
        self.assertIn('detail', response.data)

    def test_candidate_cant_view_closed_vacancy(self):
        closed_vacancy = create_vacancy_for_test(
            company=self.company,
            vacancy_name="Developer",
            description="VacancyTestDescription",
            salary=None,
            status="Closed",
            deadline=None
        )
        api_url_to_specific_vacancy = build_api_url_to_specific_vacancy(vacancy_id=closed_vacancy.id)

        response = self.client.get(path=api_url_to_specific_vacancy)

        self.assertEqual(response.status_code, 404)
        self.assertIn('detail', response.data)


class RecruiterVacancyViewsTests(APITestCase):
    api_url_to_vacancies = build_api_url_to_vacancies()

    @classmethod
    def setUpTestData(cls):
        cls.recruiter = create_recruiter_for_test()
        cls.company = create_company_for_test(cls.recruiter)

        configure_basic_groups_and_assign_permissions_to_groups()
        assign_user_to_group(cls.recruiter, group_name="Recruiter")

    def setUp(self):
        self.client.force_authenticate(self.recruiter)

    def test_recruiter_create_vacancy(self):
        vacancy_data = {
            "company": self.company.id,
            "vacancy_name": "Developer",
            "status": "Published",
            "description": "Vacancy Description",
            "salary": 100,
            'deadline': None
        }

        response = self.client.post(
            path=self.api_url_to_vacancies,
            data=vacancy_data,
            content_type="application/json"
        )

        self.assertEqual(response.status_code, 201)

        created_vacancy = Vacancy.objects.get(id=response.data['id'])
        self.assertEqual(created_vacancy.company, self.company)
        self.assertEqual(created_vacancy.vacancy_name, vacancy_data['vacancy_name'])
        self.assertEqual(created_vacancy.status, vacancy_data['status'])
        self.assertEqual(created_vacancy.description, vacancy_data['description'])
        self.assertEqual(created_vacancy.salary, vacancy_data['salary'])
        self.assertEqual(created_vacancy.deadline, None)

        self.assertEqual(response.data["id"], created_vacancy.id)
        self.assertEqual(response.data["status"], vacancy_data['status'])
        self.assertEqual(response.data["company"], self.company.id)
        self.assertEqual(response.data["vacancy_name"], vacancy_data['vacancy_name'])
        self.assertEqual(response.data["description"], vacancy_data['description'])
        self.assertEqual(response.data["salary"], vacancy_data['salary'])
        self.assertEqual(response.data['deadline'], vacancy_data['deadline'])

    def test_recruiter_partly_update_vacancy(self):
        vacancy = create_vacancy_for_test(company=self.company)
        vacancy_data_before_update = {
            'company': self.company.id,
            'vacancy_name': vacancy.vacancy_name,
            'status': vacancy.status,
            'description': vacancy.description,
            'salary': vacancy.salary,
            'deadline': vacancy.deadline,
        }
        api_url_to_specific_vacancy = build_api_url_to_specific_vacancy(vacancy_id=vacancy.id)

        data_for_update = {
            'vacancy_name': "Developer",
            'salary': 100,
            'description': "Vacancy Description",
            'status': "Closed"
        }

        response = self.client.patch(
            path=api_url_to_specific_vacancy, data=data_for_update, content_type="application/json")

        self.assertEqual(response.status_code, 200)

        vacancy.refresh_from_db()
        self.assertEqual(vacancy.vacancy_name, data_for_update['vacancy_name'])
        self.assertEqual(vacancy.salary, data_for_update['salary'])
        self.assertEqual(vacancy.description, data_for_update['description'])
        self.assertEqual(vacancy.status, data_for_update['status'])

        # Patch mustn't modify fields that weren't provided
        self.assertEqual(vacancy.company.id, vacancy_data_before_update['company'])
        self.assertEqual(vacancy.deadline, vacancy_data_before_update['deadline'])

    def test_recruiter_completely_update_vacancy(self):
        vacancy = create_vacancy_for_test(company=self.company)
        api_url_to_specific_vacancy = build_api_url_to_specific_vacancy(vacancy_id=vacancy.id)
        new_company = create_company_for_test(recruiter=self.recruiter, company_name="New Company")

        # need to avoid microseconds addiction because django json render cuts it
        tomorrow = datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(days=1)
        deadline = datetime.datetime(year=tomorrow.year, month=tomorrow.month, day=tomorrow.day, tzinfo=datetime.timezone.utc)

        data_for_update = {
            'company': new_company.id,
            'vacancy_name': "Developer",
            'salary': 100,
            'description': "Vacancy Description",
            'status': "Closed",
            'deadline': deadline
        }
        response = self.client.put(
            path=api_url_to_specific_vacancy, data=data_for_update, content_type="application/json")

        self.assertEqual(response.status_code, 200)

        # validate db state
        vacancy.refresh_from_db()
        self.assertEqual(vacancy.vacancy_name, data_for_update['vacancy_name'])
        self.assertEqual(vacancy.salary, data_for_update['salary'])
        self.assertEqual(vacancy.description, data_for_update['description'])
        self.assertEqual(vacancy.status, data_for_update['status'])
        self.assertEqual(vacancy.company.id, data_for_update['company'])
        self.assertEqual(vacancy.deadline, data_for_update['deadline'])

    def test_recruiter_delete_vacancy(self):
        vacancy = create_vacancy_for_test(company=self.company)
        api_url_to_specific_company = build_api_url_to_specific_vacancy(vacancy_id=vacancy.id)

        response = self.client.delete(
            path=api_url_to_specific_company, content_type="application/json"
        )

        self.assertEqual(response.status_code, 204)
        self.assertFalse(Vacancy.objects.filter(id=vacancy.id).exists())

    def test_recruiter_can_view_only_own_vacancies(self):
        main_recruiter_vacancy = create_vacancy_for_test(
            company=self.company,
            vacancy_name="Engineer"
        )
        another_recruiter = create_recruiter_for_test(
            username="AnotherRecruiter"
        )
        another_recruiter_company = create_company_for_test(
            another_recruiter,
            company_name="AnotherRecruiterCompanyName"
        )
        create_vacancy_for_test(
            company=another_recruiter_company,
            vacancy_name="Developer"
        )

        response = self.client.get(
            path=self.api_url_to_vacancies,
        )

        self.assertEqual(response.status_code, 200)
        expected_ids = {main_recruiter_vacancy.id}
        returned_ids = {d['id'] for d in response.data}
        self.assertEqual(expected_ids, returned_ids)

    def test_recruiter_can_view_own_specific_vacancy(self):
        vacancy = create_vacancy_for_test(company=self.company)
        api_url_to_specific_vacancy = build_api_url_to_specific_vacancy(vacancy_id=vacancy.id)

        response = self.client.get(path=api_url_to_specific_vacancy)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["id"], vacancy.id)
        self.assertEqual(response.data["status"], "Published")
        self.assertEqual(response.data["company"], vacancy.company.id)
        self.assertEqual(response.data["vacancy_name"], vacancy.vacancy_name)
        self.assertEqual(response.data["description"], vacancy.description)
        self.assertEqual(response.data["salary"], vacancy.salary)
        self.assertEqual(response.data['deadline'], vacancy.deadline)

    def test_recruiter_create_vacancy_with_default_published_status(self):
        vacancy_data = {
            "company": self.company.id,
            "vacancy_name": "Developer",
            "description": "Vacancy Description",
            "salary": 100,
            'deadline': None
        }

        response = self.client.post(
            path=self.api_url_to_vacancies,
            data=vacancy_data,
            content_type="application/json"
        )

        self.assertEqual(response.status_code, 201)
        vacancy = Vacancy.objects.get(id=response.data['id'])

        self.assertEqual(vacancy.status, "Published")
        self.assertEqual(response.data['status'], "Published")

class FilterVacanciesTests(RecruiterCandidateGroupsConfiguration):
    api_url_to_vacancies = build_api_url_to_vacancies()

    @classmethod
    def setUpTestData(cls):
        super().setUpTestData()

        cls.first_company = create_company_for_test(
            recruiter=cls.recruiter,
            company_name="az16"
        )

    def setUp(self):
        self.client.force_authenticate(self.candidate)

    def test_candidate_filters_vacancies_by_company(self):
        matching_vacancy = create_vacancy_for_test(
            company=self.first_company,
            vacancy_name="Developer",
            salary=5000,
        )
        second_company = create_company_for_test(
            recruiter=self.recruiter,
        )
        create_vacancy_for_test(
            company=second_company,
            vacancy_name="Engineer",
            salary=10000
        )

        filter_name = 'company_name'
        filter_value = 'az'

        response = self.client.get(
            path=self.api_url_to_vacancies,
            query_params={
                filter_name: filter_value,
            }
        )

        self.assertEqual(response.status_code, 200)
        expected_ids = {matching_vacancy.id}
        returned_ids = {d['id'] for d in response.data}
        self.assertEqual(expected_ids, returned_ids)

    def test_candidate_filters_vacancies_by_name_exact_lookup(self):
        matching_vacancy = create_vacancy_for_test(
            company=self.first_company,
            vacancy_name="Developer",
            salary=5000,
        )
        create_vacancy_for_test(
            company=self.first_company,
            vacancy_name="Engineer",
            salary=10000
        )

        filter_name = 'vacancy_name'
        filter_value = 'Developer'

        response = self.client.get(
            path=self.api_url_to_vacancies,
            query_params={
                filter_name: filter_value,
            }
        )

        self.assertEqual(response.status_code, 200)
        expected_ids = {matching_vacancy.id}
        returned_ids = {d['id'] for d in response.data}
        self.assertEqual(expected_ids, returned_ids)

    def test_candidate_filters_vacancies_by_name_icontains_lookup(self):

        first_matching_vacancy = create_vacancy_for_test(
            company=self.first_company,
            vacancy_name="Developer",
        )
        second_matching_vacancy = create_vacancy_for_test(
            company=self.first_company,
            vacancy_name="DevOps",
        )
        create_vacancy_for_test(
            company=self.first_company,
            vacancy_name="Engineer",
        )

        filter_name = 'vacancy_name'
        filter_value = 'Dev'

        response = self.client.get(
            path=self.api_url_to_vacancies,
            query_params={
                filter_name: filter_value,
            }
        )

        self.assertEqual(response.status_code, 200)
        expected_ids = {first_matching_vacancy.id, second_matching_vacancy.id}
        returned_ids = {d['id'] for d in response.data}
        self.assertEqual(expected_ids, returned_ids)

    def test_candidate_filters_vacancies_by_salary_lte(self):
        first_matching_vacancy = create_vacancy_for_test(
            company=self.first_company,
            vacancy_name="Developer",
            salary=5000,
        )
        second_matching_vacancy = create_vacancy_for_test(
            company=self.first_company,
            vacancy_name="DevOps",
            salary=7000
        )
        create_vacancy_for_test(
            company=self.first_company,
            vacancy_name="Engineer",
            salary=10000
        )

        filter_name = 'max_salary'
        filter_value = 7000

        response = self.client.get(
            path=self.api_url_to_vacancies,
            query_params={
                filter_name: filter_value,
            }
        )

        self.assertEqual(response.status_code, 200)
        expected_ids = {first_matching_vacancy.id, second_matching_vacancy.id}
        returned_ids = {d['id'] for d in response.data}
        self.assertEqual(expected_ids, returned_ids)

class InCorrectInputTests(APITestCase):
    api_url_to_vacancies = build_api_url_to_vacancies()

    @classmethod
    def setUpTestData(cls):
        cls.recruiter = create_recruiter_for_test()
        cls.company = create_company_for_test(cls.recruiter)

        configure_basic_groups_and_assign_permissions_to_groups()
        assign_user_to_group(cls.recruiter, group_name="Recruiter")

    def setUp(self):
        self.client.force_authenticate(self.recruiter)

    def test_recruiter_cant_create_vacancy_with_short_name(self):
        vacancy_data = {
            'company': self.company.id,
            'vacancy_name': "A",
            'description': "Company description",
            'salary': 20000,
            'status': 'Published',
            'deadline': None
        }

        response = self.client.post(
            path=self.api_url_to_vacancies,
            data=vacancy_data,
            content_type="application/json"
        )

        self.assertEqual(response.status_code, 400)
        self.assertIn('vacancy_name', response.data)
        self.assertEqual(Vacancy.objects.count(), 0)

    def test_vacancy_with_already_existing_vacancy_name_and_description_cant_be_created(self):
        first_vacancy_data = {
            'company': self.company,
            'vacancy_name': "Developer",
            'description': "Company description",
            'salary': 20000,
            'status': 'Published',
            'deadline': None
        }

        create_vacancy_for_test(**first_vacancy_data)

        invalid_vacancy_data = {
            'company': self.company.id,
            'vacancy_name': "Developer",
            'description': "Company description",
            'salary': 10000,
            'status': 'Published',
            'deadline': None
        }

        response = self.client.post(
            path=self.api_url_to_vacancies,
            data=invalid_vacancy_data,
            content_type="application/json"
        )

        self.assertEqual(response.status_code, 400)
        self.assertIn('non_field_errors', response.data)
        self.assertEqual(Vacancy.objects.count(), 1)

    def test_recruiter_cant_create_vacancy_with_deadline_less_than_current_time(self):
            vacancy_data = {
                'company': self.company.id,
                'vacancy_name': "Developer",
                'description': "Company description",
                'salary': 20000,
                'status': 'Published',
                'deadline': datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(hours=1)
            }

            response = self.client.post(
                path=self.api_url_to_vacancies,
                data=vacancy_data
            )

            self.assertEqual(response.status_code, 400)
            self.assertIn('deadline', response.data)
            self.assertEqual(Vacancy.objects.all().count(), 0)

    def test_recruiter_cant_create_vacancy_with_negative_salary(self):
        vacancy_data = {
            'company': self.company.id,
            'vacancy_name': "Developer",
            'description': "Vacancy description",
            'salary': -10000,
            'status': None,
            'deadline': None
        }

        response = self.client.post(
            path=self.api_url_to_vacancies,
            data=vacancy_data,
            content_type="application/json"
        )

        self.assertEqual(response.status_code, 400)
        self.assertIn('salary', response.data)
        self.assertEqual(Vacancy.objects.all().count(), 0)

    def test_unserializable_fields_will_be_rejected(self):
        data = {
            'company': self.company.id,
            'vacancy_name': "Developer",
            'description': "Vacancy description",
            'salary': 10000,
            'status': "Published",
            'deadline': None
        }

        # unserializable field
        data['posted_at'] = datetime.datetime.now()

        response = self.client.post(
            path=self.api_url_to_vacancies,
            data=data,
            format='json'
        )

        self.assertEqual(response.status_code, 400)
        self.assertIn('posted_at', response.data)
        self.assertEqual(Vacancy.objects.all().count(), 0)

    def test_invalid_vacancy_status(self):
        data = {
            'company': self.company.id,
            'vacancy_name': "Developer",
            'description': "Vacancy description",
            'status': "Open",
            'salary': 10000
        }

        response = self.client.post(path=self.api_url_to_vacancies, data=data)

        self.assertEqual(response.status_code, 400)
        self.assertIn('status', response.data)
        self.assertEqual(Vacancy.objects.all().count(), 0)