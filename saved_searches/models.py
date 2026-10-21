from django.conf import settings
from django.db import models
from django.http import QueryDict


## story 16: one row = one candidate search a recruiter saved, so they can re-run it and be told about new matches
## the filters are stored as the same url query string the Candidates page uses (like "skills=python&location=atlanta"),
## so a saved search always goes back through CandidateSearchForm and behaves exactly like a live search
class SavedSearch(models.Model):

    recruiter = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="saved_searches",   ## lets you write request.user.saved_searches.all()
    )
    name = models.CharField(max_length=100)
    query = models.CharField(max_length=500)

    ## candidates the recruiter has already been shown for this search; a match who isn't in here is "new"
    seen_candidates = models.ManyToManyField(
        "profiles.JobSeekerProfile",
        blank=True,
        related_name="+",   ## no reverse link needed from the profile
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]   ## newest first

    def __str__(self):
        return f"{self.name} ({self.recruiter})"

    @property
    def filters(self):
        """The saved filters as {"skills": "python"}, for showing as pills."""
        return QueryDict(self.query).dict()
