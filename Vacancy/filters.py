import django_filters
from Vacancy.models import Vacancy

class VacanciesFilter(django_filters.FilterSet):
    vacancy_name = django_filters.CharFilter(field_name="vacancy_name",lookup_expr='icontains')
    company_name = django_filters.CharFilter(field_name='company__company_name',lookup_expr='icontains')
    min_salary = django_filters.NumberFilter(field_name='salary',lookup_expr='gte')
    max_salary = django_filters.NumberFilter(field_name='salary',lookup_expr='lte')

    class Meta:
        model = Vacancy
        fields = ['vacancy_name','company__company_name', 'salary']