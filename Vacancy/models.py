from django.db import models

from Company.models import Company

VACANCY_STATUS = [
    ("Published", "Published"),
    ("Archived", "Archived"),
    ("Closed", "Closed")
]

class Vacancy(models.Model):
    company = models.ForeignKey(Company, on_delete=models.CASCADE)
    vacancy_name = models.CharField(max_length=100)
    # can be without description but null = False to prevent data inconsistency
    description = models.TextField(blank=True)
    salary = models.IntegerField(null=True, blank=True)
    posted_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(choices=VACANCY_STATUS, default="Published", max_length=15)
    deadline = models.DateTimeField(null=True, blank=True)