from django.db import models
from django.conf import settings
from geopy.geocoders import Nominatim
class JobSeekerProfile(models.Model):
    profile_picture = models.ImageField(upload_to='profile_photos/', blank = True, null = True) # Images will be stored in MEDIA_ROOT/photos/
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    location = models.CharField(max_length=150, blank=True)
    # map pin, filled in from `location` on save (see save below); used for applicant clusters (story 19)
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

    ## story 19: turn the location text ("Atlanta, GA") into a map pin, the same way jobs do
    ## only looks it up when there's no pin yet or the seeker changed their location; clearing the location clears the pin
    ## if the lookup fails (no internet, unknown place) the profile still saves, just without a pin
    def save(self, *args, **kwargs):
        old_location = None
        if self.pk:
            old_location = JobSeekerProfile.objects.filter(pk=self.pk).values_list("location", flat=True).first()

        if not self.location:
            self.latitude = self.longitude = None
        elif self.latitude is None or (self.pk and self.location != old_location):
            self.latitude = self.longitude = None   ## drop the old pin so a failed lookup doesn't leave it at the old place
            try:
                result = Nominatim(user_agent="cs2340-job-board").geocode(self.location, timeout=10)
                if result:
                    self.latitude, self.longitude = result.latitude, result.longitude
            except Exception:
                pass

        super().save(*args, **kwargs)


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