from django.db import models
from django.conf import settings
from django.core.exceptions import ValidationError

# Create your models here.
class Report(models.Model):
    reason = models.TextField(blank=False)

    class Status(models.TextChoices):
        REVIEW = "review", "Review"
        DISMISSED = "dismissed", "Dismissed"
        ACTION_TAKEN = "action_taken", "Action Taken"
    
    reporter = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="submitted_reports",
    )

    reported_job = models.ForeignKey(
        "jobs.Job",
        on_delete=models.CASCADE,
        related_name="reported_jobs",
        blank=True,
        null=True,
    )

    reported_user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name = "reported_users",
        blank=True,
        null=True,
    )

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.REVIEW,
    )
    
    created_at = models.DateTimeField(auto_now_add=True)

    def clean(self):
        super().clean()
        if (self.reported_user is None) == (self.reported_job is None):
            raise ValidationError(
                "A report must concern exactly either one user or one job posting."
            )
    
    def __str__(self):
        if (self.reported_job):
            type = str(self.reported_job)
        else:
            type = str(self.reported_user)
        return str(self.id) + " - " + type

    @classmethod
    def close_review_reports(cls, *, status, job=None, user=None):
        if job is None and user is None:
            return 0

        open_reports = cls.objects.exclude(status__in=[cls.Status.DISMISSED, cls.Status.ACTION_TAKEN])
        if job is not None:
            open_reports = open_reports.filter(reported_job=job)
        else:
            open_reports = open_reports.filter(reported_user=user)

        return open_reports.update(status=status)



