from Vacancy.tests.base import VacancyBaseTests, generate_vacancy_data


class VacancyTests(VacancyBaseTests):
    pass

class VacancyPermittedAccessTests(VacancyTests):
    # Candidate can access vacancy and vacancies
    def test_candidate_can_access_vacancies(self):
        self.client.force_login(self.candidate)
        response = self.client.get(self.api_url_to_specific_vacancy)
        self.assertEqual(response.status_code, 200)

    def test_candidate_can_access_specific_vacancy(self):
        response = self.client.get(self.api_url_to_vacancies)
        self.assertEqual(response.status_code, 200)

    # Recruiter can update vacancy info
    def test_recruiter_can_update_vacancy_name(self):
        data = {
            'vacancy_name': 'UpdatedVacancyName'
        }
        self.client.force_login(self.recruiter)
        response = self.client.patch(self.api_url_to_specific_vacancy, data=data)
        self.assertEqual(response.status_code, 200)

    # Recruiter can create vacancy
    def test_recruiter_can_create_vacancy(self):
        vacancy_data = generate_vacancy_data(self.company)
        self.client.force_login(self.recruiter)
        response = self.client.post(
            self.api_url_to_vacancies, data=vacancy_data)
        self.assertEqual(response.status_code, 201)

    def test_recruiter_can_update_vacancy_status(self):
        data = {
            'status': 'Closed'
        }
        self.client.force_login(self.recruiter)
        response = self.client.patch(self.api_url_to_specific_vacancy, data=data)
        self.assertEqual(response.status_code, 200)

class VacancyNotPermittedAccessTests(VacancyTests):
    # Candidate can not create vacancy
    def test_candidate_can_not_create_vacancy(self):
        self.client.force_login(self.candidate)
        response = self.client.post(self.api_url_to_vacancies)
        self.assertEqual(response.status_code, 403)

    # Candidate can not delete vacancy
    def test_candidate_can_not_delete_vacancy(self):
        self.client.force_login(self.candidate)
        response = self.client.delete(self.api_url_to_specific_vacancy)
        self.assertEqual(response.status_code, 403)

    # Candidate can not update vacancy info
    def test_candidate_can_not_update_vacancy(self):
        self.client.force_login(self.candidate)
        response = self.client.patch(self.api_url_to_specific_vacancy)
        self.assertEqual(response.status_code, 403)

        response = self.client.put(self.api_url_to_specific_vacancy)
        self.assertEqual(response.status_code, 403)

    # Recruiter can not check all vacancies
    def test_recruiter_can_not_check_vacancies(self):
        self.client.force_login(self.recruiter)
        response = self.client.get(self.api_url_to_vacancies)
        self.assertEqual(response.status_code, 403)

    def test_recruiter_can_not_update_vacancy_posted_by_another_recruiter(self):
        data = {
            'status': 'Closed'
        }
        new_recruiter = self.create_recruiter_for_test(
            username="NewTestRecruiter"
        )
        self.client.force_login(new_recruiter)
        response = self.client.patch(self.api_url_to_specific_vacancy, data=data)
        self.assertEqual(response.status_code, 403)

    def test_recruiter_can_not_get_access_to_vacancy_posted_by_another_recruiter(self):
        new_recruiter = self.create_recruiter_for_test(
            username="NewTestRecruiter"
        )
        self.client.force_login(new_recruiter)
        response = self.client.get(self.api_url_to_specific_vacancy)
        self.assertEqual(response.status_code, 403)