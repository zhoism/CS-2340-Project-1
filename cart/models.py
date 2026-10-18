from django.conf import settings
from django.db import models


## story 10: one row = one job a seeker put in their cart to compare before applying
## the cart is just all of a user's SavedJob rows, so it stays saved after logging out
class SavedJob(models.Model):

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="saved_jobs",   ## lets you write request.user.saved_jobs.all()
    )
    job = models.ForeignKey(
        "jobs.Job",
        on_delete=models.CASCADE,
        related_name="saved_by",
    )
    added_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["added_at"]   ## oldest first, the order they were added
        ## a job can only be in someone's cart once
        constraints = [models.UniqueConstraint(fields=["user", "job"], name="unique_saved_job")]

    def __str__(self):
        return f"{self.user} - {self.job}"
