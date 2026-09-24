from django.db import models
from django.conf import settings
class JobSeekerProfile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    bio = models.TextField(blank = True)
    headline = models.CharField(max_length = 150, blank=True)
    skills = models.TextField(blank=True)
    education = models.TextField(blank=True)
    work = models.TextField(blank=True)
    experience = models.TextField(blank=True)
    github_url = models.URLField(blank=True)
    linkedin_url = models.URLField(blank=True)
    portfolio_url = models.URLField(blank=True)
    def __str__(self):
        return f"{str(self.user)}'s profile"
