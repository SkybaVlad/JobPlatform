import datetime
from django.test import TestCase
from Vacancy import models as vacancy_models
from tests.mixins import CreateRecruiterMixin, CreateVacancyMixin, CreateCandidateMixin, CreateCompanyMixin

class VacancyModelTests(CreateVacancyMixin,
                        CreateRecruiterMixin,
                        CreateVacancyMixin,
                        CreateCandidateMixin,
                        CreateCompanyMixin,
                        TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.recruiter = cls.create_recruiter_for_test()
        cls.company = cls.create_company_for_test(cls.recruiter)

class ValidInputTests(VacancyModelTests):

    def test_create_vacancy_without_salary_mention(self):
        vacancy = self.create_vacancy_for_test(self.company)
        self.assertTrue(vacancy_models.Vacancy.objects.filter(vacancy_name=vacancy.vacancy_name).exists())

    def test_create_vacancy_with_salary_mention(self):
        vacancy = self.create_vacancy_for_test(self.company)
        self.assertTrue(vacancy_models.Vacancy.objects.filter(vacancy_name=vacancy.vacancy_name).exists())

    def test_create_multiple_vacancies_that_related_to_one_company(self):
        first_vacancy = self.create_vacancy_for_test(self.company, vacancy_name="FirstTestVacancy")
        second_vacancy = self.create_vacancy_for_test(self.company, vacancy_name="SecondTestVacancy")

        self.assertTrue(vacancy_models.Vacancy.objects.filter(vacancy_name=first_vacancy.vacancy_name).exists())
        self.assertTrue(vacancy_models.Vacancy.objects.filter(vacancy_name=second_vacancy.vacancy_name).exists())

    def test_create_vacancy_with_deadline(self):
        from datetime import datetime, timedelta
        deadline = datetime.now() + timedelta(days=10)
        self.create_vacancy_for_test(self.company, deadline=deadline)
        self.assertTrue(vacancy_models.Vacancy.objects.filter(deadline=deadline).exists())

    def test_create_two_vacancies_with_same_name_and_company_but_different_description(self):
        pass

    def test_create_vacancy_with_description(self):
        vacancy = self.create_vacancy_for_test(self.company, description="Vacancy Description")
        self.assertTrue(vacancy_models.Vacancy.objects.filter(vacancy_name=vacancy.vacancy_name).exists())

    def test_create_vacancy_without_description(self):
        vacancy = self.create_vacancy_for_test(self.company, description=None)
        self.assertTrue(vacancy_models.Vacancy.objects.filter(vacancy_name=vacancy.vacancy_name).exists())

    def test_update_vacancy_status(self):
        vacancy = self.create_vacancy_for_test(self.company)
        vacancy.status = "Closed"
        vacancy.save()
        self.assertTrue(vacancy_models.Vacancy.objects.filter(status="Closed").exists())

    def test_update_vacancy_company(self):
        new_company = self.create_company_for_test(self.recruiter, company_name="NewTestCompany")
        vacancy = self.create_vacancy_for_test(self.company)
        vacancy.company = new_company
        vacancy.save()
        self.assertTrue(vacancy_models.Vacancy.objects.filter(company=new_company).exists())

    def test_update_vacancy_deadline(self):
        vacancy = self.create_vacancy_for_test(self.company)
        new_deadline = datetime.datetime.now() + datetime.timedelta(days=10)
        vacancy.deadline = new_deadline
        vacancy.save()
        self.assertTrue(vacancy_models.Vacancy.objects.filter(deadline=new_deadline).exists())

    def test_update_vacancy_salary(self):
        vacancy = self.create_vacancy_for_test(self.company)
        vacancy.salary = 10000
        vacancy.save()
        self.assertTrue(vacancy_models.Vacancy.objects.filter(salary=10000).exists())

    def test_update_description(self):
        vacancy = self.create_vacancy_for_test(self.company)
        vacancy.description = "New Description"
        vacancy.save()
        self.assertTrue(vacancy_models.Vacancy.objects.filter(description="New Description").exists())

    def delete_vacancy(self):
        pass

class InvalidInputTests(VacancyModelTests):
    def test_create_vacancy_without_company(self):
        with self.assertRaises():
            self.create_vacancy_for_test(company=None)

    def test_create_vacancy_without_status(self):
        with self.assertRaises():
            self.create_vacancy_for_test(company=self.company,status=None)

    def test_create_vacancy_without_name(self):
        with self.assertRaises():
            self.create_vacancy_for_test(company=self.company,vacancy_name=None)