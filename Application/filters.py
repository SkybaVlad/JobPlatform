import django_filters

from Application.models import Application, APPLICATION_STATUS

class VacancyApplicationFilter(django_filters.FilterSet):
    status = django_filters.ChoiceFilter(choices=APPLICATION_STATUS, field_name='status')
    candidate = django_filters.NumberFilter(field_name='candidate__id', lookup_expr='exact')

    class Meta:
        model = Application
        fields = ['status', 'candidate__id']