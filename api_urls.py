from django.urls import reverse

def build_api_url_to_user_specific_application(application_id: int, user_id: int):
    if not isinstance(application_id, int):
        raise TypeError('application_id must be an integer')
    if user_id <= 0:
        raise ValueError('application_id must be greater than 0')
    if not isinstance(user_id, int):
        raise TypeError('user_id must be an integer')
    if user_id <= 0:
        raise ValueError('user_id must be greater than 0')
    return reverse('user-application-detail', args=[user_id,application_id])

def build_api_url_to_user_applications(user_id: int):
    if not isinstance(user_id, int):
        raise TypeError('user_id must be an integer')
    if user_id <= 0:
        raise ValueError('user_id must be greater than 0')
    return reverse('user-applications', kwargs={'user_id': user_id})

def build_api_url_to_withdraw_specific_application(vacancy_id: int, application_id: int):
    if not isinstance(application_id, int):
        raise TypeError('application_id must be an integer')
    if application_id <= 0:
        raise ValueError('application_id must be greater than 0')
    if not isinstance(vacancy_id, int):
        raise TypeError('vacancy_id must be an integer')
    if vacancy_id <= 0:
        raise ValueError('vacancy_id must be greater than 0')
    return reverse('vacancy-application-withdraw', args=[vacancy_id, application_id])

def validate_id(field_name: str, value: int):
    if not isinstance(field_name, str):
        raise TypeError(f"Field {field_name} must be a string")
    if not isinstance(value, int):
        raise TypeError(f'{field_name} must be an integer')
    if value <= 0:
        raise ValueError(f'{field_name} must be greater than 0')

def build_api_url_to_specific_vacancy_applications(vacancy_id: int):
    if not isinstance(vacancy_id, int):
        raise TypeError('vacancy_id must be an integer')
    if vacancy_id <= 0:
        raise ValueError('vacancy_id must be greater than 0')
    return reverse('vacancy-applications', args=[vacancy_id])

def build_api_url_to_specific_vacancy_application(vacancy_id: int, application_id: int):
    if not isinstance(vacancy_id, int):
        raise TypeError('vacancy_id must be an integer')
    if vacancy_id <= 0:
        raise ValueError('vacancy_id must be greater than 0')
    if not isinstance(application_id, int):
        raise TypeError('application_id must be an integer')
    if application_id <= 0:
        raise ValueError('application_id must be greater than 0')
    return reverse('vacancy-application-detail', args=[vacancy_id, application_id])

def build_api_url_to_all_user_resumes():
    return reverse('resumes')

def build_api_url_to_specific_user_resume(resume_id: int):
    if not isinstance(resume_id, int):
        raise TypeError('resume_id must be an integer')
    if resume_id <= 0:
        raise ValueError('resume_id must be greater than 0')
    return reverse('resume-detail', args=[resume_id])

def build_api_url_to_vacancies():
    return reverse('vacancies')

def build_api_url_to_specific_vacancy(vacancy_id: int):
    if not isinstance(vacancy_id, int):
        raise TypeError('Vacancy id must be an integer')
    if vacancy_id <= 0:
        raise ValueError('Vacancy id must positive number')
    return reverse('vacancy-detail', args=[vacancy_id])

def build_api_url_to_companies():
    return reverse('companies')

def build_api_url_to_specific_company (company_id):
    if not isinstance(company_id, int):
        raise TypeError('company_id must be an integer')
    return reverse('company-detail', args=[company_id])

def build_api_url_to_get_token_pair():
    return reverse('token_obtain_pair')

def build_api_url_to_refresh_token():
    return reverse('token_refresh')

def build_api_url_to_logout():
    return reverse('logout')

def build_api_url_to_registration():
    return reverse('registration')

def build_api_url_to_user_detail(user_id: int):
    if not isinstance(user_id, int):
        raise TypeError('User id must be an integer')
    if user_id <= 0:
        raise ValueError('User id must be positive')
    return reverse('user-detail', args=[user_id])
