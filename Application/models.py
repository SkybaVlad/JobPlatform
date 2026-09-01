from django.core.exceptions import ValidationError
from django.db import models
from User.models import User
from Vacancy.models import Vacancy
from Resume.models import Resume

APPLICATION_STATUS = [
    ("Pending", "Pending"),
    ("Reviewed", "Reviewed"),
    ("Interviewed", "Interviewed"),
    ("Accepted", "Accepted"),
    ("Rejected", "Rejected"),
    ("Withdrawn", "Withdrawn")
]

class Application(models.Model):
    vacancy = models.ForeignKey(Vacancy, on_delete=models.CASCADE)
    candidate = models.ForeignKey(User, on_delete=models.CASCADE)
    resume = models.ForeignKey(Resume, on_delete=models.CASCADE)
    status = models.CharField(choices=APPLICATION_STATUS, default="Pending", max_length=15)
    posted_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["vacancy", "candidate"],
                name="one_candidate_application_per_vacancy",
                violation_error_code="detail",
                violation_error_message="Candidate can not apply more than one application for one vacancy."
            )
        ]
        permissions = [
            ("withdraw_application", "Can withdraw application"),
        ]

    def save(self, *args, **kwargs):
        self.full_clean(exclude=['resume'])
        return super().save(*args, **kwargs)