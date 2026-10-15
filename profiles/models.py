from django.db import models
from django.conf import settings
class JobSeekerProfile(models.Model):
    profile_picture = models.ImageField(upload_to='profile_photos/', blank = True, null = True) # Images will be stored in MEDIA_ROOT/photos/
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    location = models.CharField(max_length=150, blank=True)
    # map pin (click-to-pin), used for applicant clusters (story 19); hidden when show_location is off
    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)
    # preferred commute radius for the jobs map (story 9); blank = no preference
    commute_radius_miles = models.PositiveIntegerField(null=True, blank=True)
    biography = models.TextField(blank = True)
    headline = models.CharField(max_length = 150, blank=True)
    skills = models.TextField(blank=True)
    github_url = models.URLField(blank=True)
    linkedin_url = models.URLField(blank=True)
    portfolio_url = models.URLField(blank=True)

    #privacy settings
    show_location = models.BooleanField(default=True)
    show_headline = models.BooleanField(default=True)
    show_skills = models.BooleanField(default=True)
    show_bio = models.BooleanField(default = True)
    show_education = models.BooleanField(default = True)
    show_experience = models.BooleanField(default = True)
    show_projects = models.BooleanField(default=True)
    show_links = models.BooleanField(default = True)

    
    # for each word in skills split them. This is for the design of the template
    def skill_list(self):
        return [s.strip() for s in self.skills.split(",") if s.strip()]
    def __str__(self):
        return f"{str(self.user)}'s profile"


# Model to be able to add multiple different educations and experiences
class Education(models.Model):
    profile = models.ForeignKey(JobSeekerProfile, on_delete=models.CASCADE, related_name="education_entries")
    school_name = models.CharField(max_length=150)
    major = models.CharField(max_length=150, blank=True)
    description = models.TextField(blank=True)
    start_date = models.DateField(null=True, blank=True)
    end_date = models.DateField(null=True, blank=True)

class WorkExperience(models.Model):
    profile = models.ForeignKey(JobSeekerProfile, on_delete=models.CASCADE, related_name="work_entries")
    workplace_name = models.CharField(max_length=150)
    title = models.CharField(max_length=150, blank=True)
    description = models.TextField(blank=True)
    start_date = models.DateField(null=True, blank=True)
    end_date = models.DateField(null=True, blank=True)

#projects 
class Project(models.Model):
    profile = models.ForeignKey(JobSeekerProfile, on_delete=models.CASCADE, related_name="project_entries")
    name = models.CharField(max_length=150)
    description = models.TextField(blank=True)
    link = models.URLField(blank=True)