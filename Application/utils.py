from django.http import Http404

from Vacancy.models import Vacancy


def get_vacancy_select_related_to_company_or_404(vacancy_id: int):
    if not isinstance(vacancy_id, int):
        raise TypeError("vacancy_id must be an integer")

    if vacancy_id < 1:
        raise ValueError("vacancy_id must be greater than 0")

    try:
        return Vacancy.objects.select_related(
            "company"
        ).get(
            id=vacancy_id
        )
    except Vacancy.DoesNotExist:
        raise Http404
