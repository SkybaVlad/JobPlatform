from django.db import models
from User.models import User

# Create your models here.
class Company(models.Model):
    # user cant enter empty name and our db does not store null values -> name should always be provided
    company_name = models.CharField(max_length=100)

    # user is allowed to skip or enter something but if user skip this field the db will store ""
    description = models.TextField(blank=True)

    recruiter = models.ForeignKey(User, on_delete=models.CASCADE)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['company_name', 'description'],
                name='unique_company'
            )
        ]