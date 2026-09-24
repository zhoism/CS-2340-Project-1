from django.db import models
from django.conf import settings
class JobSeekerProfile(models.Model):
    pfp = models.ImageField(upload_to='profile_photos/', blank = True, null = True) # Images will be stored in MEDIA_ROOT/photos/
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
    # for each word in skills split them. This is for the design of the template
    def skill_list(self):
        return [s.strip() for s in self.skills.split(",") if s.strip()]
    def __str__(self):
        return f"{str(self.user)}'s profile"
