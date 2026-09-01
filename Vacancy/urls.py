from django.urls import path
from . import views
urlpatterns = [
    path("", views.VacancyList.as_view(), name="vacancies"),
    path("<int:vacancy_id>/", views.VacancyDetail.as_view(), name='vacancy-detail')
]