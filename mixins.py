from django.db.models import Q
from django.http import HttpRequest
from rest_framework.request import Request
from Vacancy.models import Vacancy


class ExcludeArchivedANDClosedVacanciesMixin:
    def get_queryset(self):

        if not hasattr(self, 'request'):
            raise AttributeError('self must contain a request attribute')
        request = getattr(self, 'request')

        if not isinstance(request, HttpRequest) and not isinstance(request, Request):
            raise TypeError('Request must be an HttpRequest or Request object')

        queryset = Vacancy.objects.all()

        if self.request.user.role == "Candidate":
            queryset = queryset.exclude(Q(status="Closed") | Q(status="Archived"))

        return queryset


class ToRepresentationMixin:

    def to_representation(self, instance):
        if not hasattr(super(), "to_representation"):
            raise AttributeError('')
        if not hasattr(instance, 'id'):
            raise AttributeError('')

        ret = super().to_representation(instance)
        ret['id'] = instance.id
        return ret