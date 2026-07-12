from django.db import models

from User.models import User


class Resume(models.Model):
    candidate = models.ForeignKey(User, on_delete=models.CASCADE)
    resume_file = models.FileField(upload_to="resumes/")
