from django.db import models
from django.core.exceptions import ValidationError

from User.models import User

def validate_length(value):
    if len(value) < 2:
        raise ValidationError('Can not be empty string')

def validate_company_name_content(company_name: str):

    if company_name.startswith(" ") or company_name.endswith(" "):
        raise ValidationError('Company name can not start or end with whitespace')

    splitted = company_name.split(' ')

    for word in splitted:
        if not word.isalnum():
            raise ValidationError('Company name can only contain letters, digits and whitespaces between names')

class Company(models.Model):
    company_name = models.CharField(max_length=100, validators=[
        validate_length, validate_company_name_content
    ])
    description = models.TextField(blank=True)
    recruiter = models.ForeignKey(User, on_delete=models.CASCADE)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['company_name', 'description'],
                name='unique_company'
            )
        ]

    def save(self, *args, **kwargs):
        self.full_clean(exclude=["recruiter"])
        return super(Company, self).save(*args, **kwargs)