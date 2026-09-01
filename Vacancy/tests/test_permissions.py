import datetime

from Vacancy.models import Vacancy
from tests.helpers import create_recruiter_for_test, create_company_for_test, \
    create_vacancy_for_test, assign_user_to_group
from tests.base import RecruiterCandidateGroupsConfiguration
from api_urls import build_api_url_to_specific_vacancy, build_api_url_to_vacancies


class VacancyNotPermittedAccessTests(RecruiterCandidateGroupsConfiguration):
    @classmethod
    def setUpTestData(cls):
        super().setUpTestData()
        cls.company = create_company_for_test(cls.recruiter)
        cls.vacancy = create_vacancy_for_test(cls.company,
                                              vacancy_name="VacancyTestName",
                                              description="VacancyTestDescription",
                                              salary=None,
                                              status="Published",
                                              deadline=None)
        cls.api_url_to_specific_vacancy = build_api_url_to_specific_vacancy(cls.vacancy.id)
        cls.api_url_to_vacancies = build_api_url_to_vacancies()

    def test_candidate_cant_create_vacancy(self):
        vacancy_data = {
            "company": self.company.id,
            "vacancy_name": "Developer",
            "status": "Published",
            "description": "Vacancy Description",
            "salary": 100,
        }
        self.client.force_authenticate(self.candidate)

        response = self.client.post(path=self.api_url_to_vacancies, data=vacancy_data)

        self.assertEqual(response.status_code, 403)
        self.assertIn('detail', response.data)
        self.assertFalse(Vacancy.objects.filter(vacancy_name=vacancy_data['vacancy_name']).exists())

    def test_candidate_cant_delete_vacancy(self):
        self.client.force_authenticate(self.candidate)

        response = self.client.delete(path=self.api_url_to_specific_vacancy)

        self.assertEqual(response.status_code, 403)
        self.assertIn('detail', response.data)
        self.assertTrue(Vacancy.objects.filter(id=self.vacancy.id).exists())

    def test_candidate_cant_partly_update_vacancy(self):
        data = {
            'salary': 100000
        }
        old_vacancy_salary = self.vacancy.salary
        self.client.force_authenticate(self.candidate)

        response = self.client.patch(path=self.api_url_to_specific_vacancy, data=data)

        self.assertEqual(response.status_code, 403)
        self.assertIn('detail', response.data)

        self.vacancy.refresh_from_db()
        self.assertEqual(self.vacancy.salary, old_vacancy_salary)

    def test_candidate_cant_completely_update_vacancy(self):
        old_data = {
            "company": self.company,
            "vacancy_name": self.vacancy.vacancy_name,
            "status": self.vacancy.status,
            "description": self.vacancy.description,
            "salary": self.vacancy.salary,
            'deadline': self.vacancy.deadline,
        }
        new_company = create_company_for_test(self.recruiter, company_name="New Company")
        vacancy_data = {
            "company": new_company.id,
            "vacancy_name": "Developer",
            "status": "Published",
            "description": "Vacancy Description",
            "salary": 100,
            "deadline": datetime.datetime.now() + datetime.timedelta(days=1)
        }

        self.client.force_authenticate(self.candidate)

        response = self.client.put(
            path=self.api_url_to_specific_vacancy, data=vacancy_data, content_type='application/json'
        )

        self.assertEqual(response.status_code, 403)
        self.assertIn('detail', response.data)

        self.vacancy.refresh_from_db()
        self.assertEqual(self.vacancy.company, old_data['company'])
        self.assertEqual(self.vacancy.vacancy_name, old_data['vacancy_name'])
        self.assertEqual(self.vacancy.status, old_data['status'])
        self.assertEqual(self.vacancy.description, old_data['description'])
        self.assertEqual(self.vacancy.salary, old_data['salary'])
        self.assertEqual(self.vacancy.deadline, old_data['deadline'])

    def test_recruiter_cannot_create_vacancy_using_not_own_company(self):
        new_recruiter = create_recruiter_for_test(username="New Recruiter")
        assign_user_to_group(new_recruiter, group_name="Recruiter")

        new_company = create_company_for_test(recruiter=new_recruiter,
                                              company_name="New Company",
                                              description="New Company Description")

        data = {
            "company": new_company.id,
            "vacancy_name": "Developer",
            "description": "New Vacancy Description",
            "salary": 100,
            "status": "Published",
            "deadline": None
        }

        self.client.force_authenticate(self.recruiter)

        response = self.client.post(
            path=self.api_url_to_vacancies,
            data=data,
            content_type='application/json'
        )

        self.assertEqual(response.status_code, 403)
        self.assertIn('company', response.data)
        self.assertFalse(Vacancy.objects.filter(company=new_company).exists())

    def test_recruiter_cant_update_vacancy_posted_by_another_recruiter(self):
        old_vacancy_status = self.vacancy.status
        data = {
            'status': 'Closed'
        }
        new_recruiter = create_recruiter_for_test(username="NewTestRecruiter")
        assign_user_to_group(new_recruiter, group_name="Recruiter")

        self.client.force_authenticate(new_recruiter)

        response = self.client.patch(path=self.api_url_to_specific_vacancy, data=data)
        self.assertEqual(response.status_code, 403)
        self.assertIn('detail', response.data)

        self.vacancy.refresh_from_db()
        self.assertEqual(self.vacancy.status, old_vacancy_status)

    def test_recruiter_cant_completely_change_another_recruiter_vacancy(self):
        new_recruiter = create_recruiter_for_test(username="NewTestRecruiter")
        new_company = create_company_for_test(recruiter=new_recruiter, company_name="Technology")
        assign_user_to_group(new_recruiter, group_name="Recruiter")

        vacancy_info_before_updating = {
            'company': self.vacancy.company,
            'vacancy_name': self.vacancy.vacancy_name,
            'status': self.vacancy.status,
            'description': self.vacancy.description,
            'salary': self.vacancy.salary,
            'deadline': self.vacancy.deadline,
        }

        data_for_updating = {
            'company': new_company.id,
            'vacancy_name': 'Developer',
            'status': 'Closed',
            'description': 'Vacancy Description',
            'salary': 11111,
            'deadline': None
        }

        self.client.force_authenticate(new_recruiter)

        response = self.client.put(path=self.api_url_to_specific_vacancy, data=data_for_updating, content_type="application/json")

        self.assertEqual(response.status_code, 403)
        self.assertIn('detail', response.data)
        self.vacancy.refresh_from_db()
        self.assertEqual(self.vacancy.company, vacancy_info_before_updating['company'])
        self.assertEqual(self.vacancy.vacancy_name, vacancy_info_before_updating['vacancy_name'])
        self.assertEqual(self.vacancy.status, vacancy_info_before_updating['status'])
        self.assertEqual(self.vacancy.description, vacancy_info_before_updating['description'])
        self.assertEqual(self.vacancy.salary, vacancy_info_before_updating['salary'])
        self.assertEqual(self.vacancy.deadline, vacancy_info_before_updating['deadline'])

    def test_recruiter_cant_get_access_to_vacancy_posted_by_another_recruiter(self):
        new_recruiter = create_recruiter_for_test(
            username="NewTestRecruiter"
        )
        assign_user_to_group(new_recruiter, group_name="Recruiter")

        self.client.force_authenticate(new_recruiter)

        response = self.client.get(path=self.api_url_to_specific_vacancy)

        self.assertEqual(response.status_code, 403)
        self.assertIn('detail', response.data)

    def test_recruiter_cant_delete_not_own_vacancy(self):
        new_recruiter = create_recruiter_for_test(
            username="NewTestRecruiter"
        )
        assign_user_to_group(new_recruiter, group_name="Recruiter")

        self.client.force_authenticate(new_recruiter)

        response = self.client.delete(
            path=self.api_url_to_specific_vacancy
        )

        self.assertEqual(response.status_code, 403)
        self.assertIn('detail', response.data)
        self.assertTrue(Vacancy.objects.filter(id=self.vacancy.id).exists())