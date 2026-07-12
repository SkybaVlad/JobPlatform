from django.db import models
from django.contrib.auth.models import AbstractUser

ROLE_CHOICES = [
    ("Candidate", "Candidate"),
    ("Recruiter", "Recruiter")
]

class User(AbstractUser):
    role = models.CharField(choices=ROLE_CHOICES, max_length=15)
