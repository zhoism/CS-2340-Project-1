from django.db import models
from django.conf import settings

# Create your models here.
class Application(models.Model):
    class Status(models.TextChoices):
        APPLIED = "applied", "Applied"
        REVIEW = "review", "Review"
        INTERVIEW = "interview", "Interview"
        OFFER = "offer", "Offer"
        CLOSED = "closed", "Closed"

    applicant = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="applications",
    )

    job = models.ForeignKey(
        "jobs.Job",
        on_delete=models.CASCADE,
        related_name="applications",
    )

    resume = models.FileField(
        upload_to="application_resumes/",
        blank=True,
        null=True,
    )

    additional_info = models.TextField(blank=True)

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.APPLIED,
    )

    created_at = models.DateTimeField(auto_now_add=True)

    # only allows 1 unique application to a job per person
    class Meta:
        constraints = [models.UniqueConstraint(fields=["applicant", "job"], name="unique_application_per_job")]

    def __str__(self):
        return str(self.applicant) + " - " + str(self.job)

