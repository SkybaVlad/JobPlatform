from django.urls import reverse


def get_login_api_url():
    return reverse('login')

def get_logout_api_url():
    return reverse('logout')

def get_register_api_url():
    return reverse('registration')

def get_user_detail_api_url(user_id: int):
    if not isinstance(user_id, int):
        raise TypeError('User id must be an integer')
    if user_id <= 0:
        raise ValueError('User id must be positive')
    return reverse('user-detail', args=[user_id])