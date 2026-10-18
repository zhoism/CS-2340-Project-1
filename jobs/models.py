from django.conf import settings
from django.db import models
from geopy.geocoders import Nominatim
import logging
logger = logging.getLogger(__name__)

class Job(models.Model):
    """One job posting, created and owned by a recruiter."""

    ## choices of remote/hybrid/onsite
    class RemoteType(models.TextChoices):
        ON_SITE = "on_site", "On-site"
        REMOTE = "remote", "Remote"
        HYBRID = "hybrid", "Hybrid"
    
    #Salary Choices, whether it is hourly monthly or yearly
    class SalaryPeriod(models.TextChoices):
        HOURLY = "hourly", "per hour"
        MONTHLY = "monthly", "per month"
        YEARLY = "yearly", "per year"


    #Status of job posting
    class Status(models.TextChoices):
        ACTIVE = "active", "Active"
        CLOSED = "closed", "Closed"
        REMOVED = "removed", "Removed by moderator"


    #posted_by is the recruiter that posted it,
    #
    posted_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,   # Deleting the recruiter cascades, and deletes all jbos
        related_name="jobs",        # lets you write request.user.jobs.all()
    )



    #recruiter filled attributes
    title = models.CharField(max_length=150)
    company = models.CharField(max_length=150)
    description = models.TextField()

    ##skills
    skills = models.TextField(
        blank=True,
        help_text="Comma-separated, for example 'Python, Java, SQL'",
    )


    location = models.CharField(max_length=150)
    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)

    ## remote type chooses from the choices above
    remote_type = models.CharField(
        max_length=10, choices=RemoteType.choices, default=RemoteType.ON_SITE
    )

    ## salary range, min and max
    salary_min = models.PositiveIntegerField(null=True, blank=True)
    salary_max = models.PositiveIntegerField(null=True, blank=True)
    salary_period = models.CharField(
        max_length=10, choices=SalaryPeriod.choices, default=SalaryPeriod.YEARLY
    )

    ##visa sponsor is defaulted to false
    visa_sponsorship = models.BooleanField(default=False)


    #choosing status from menu of choices
    status = models.CharField(
        max_length=10, choices=Status.choices, default=Status.ACTIVE
    )
    created_at = models.DateTimeField(auto_now_add=True)   # auto added date on create
    updated_at = models.DateTimeField(auto_now=True)       # every save updates automatically

    class Meta:
        ordering = ["-created_at"]   #Default order is newest

    def __str__(self):
        return f"{self.title} at {self.company}" # return as string

    def save(self, *args, **kwargs):
        # find the old location (None if this is a new job)
        old_location = None
        if self.pk:
            old_location = (
                Job.objects.filter(pk=self.pk)
                .values_list("location", flat=True)
                .first()
            )

        #location_changed = old_location != self.location
        missing_coords = self.latitude is None or self.longitude is None

        # only geocode when there's a location and missing coordinates, and skip remote jobs
        if (
            self.location
            and self.remote_type != self.RemoteType.REMOTE
            and missing_coords
        ):
            try:
                geolocator = Nominatim(user_agent="cs2340-job-board")
                result = geolocator.geocode(self.location, timeout=10)
                if result:
                    self.latitude = result.latitude
                    self.longitude = result.longitude
            except Exception as e:
                logger.warning("Geocoding failed for %r: %r", self.location, e)

        super().save(*args, **kwargs)

    # derived values

    _ANNUAL_MULTIPLIER = {
        SalaryPeriod.HOURLY: 2080,   # 40 h/week * 52 weeks
        SalaryPeriod.MONTHLY: 12,
        SalaryPeriod.YEARLY: 1,
    }

    @property 
    def annual_salary_min(self):
        """Salary_min is converted into yearly number, so it's comparable. """
        if self.salary_min is None:
            return None
        return self.salary_min * self._ANNUAL_MULTIPLIER[self.salary_period]

    @property
    def annual_salary_max(self):
        if self.salary_max is None:
            return None
        return self.salary_max * self._ANNUAL_MULTIPLIER[self.salary_period]

    @property
    def skill_list(self):
        """Skills split into a list for display as pills, same as JobSeekerProfile."""
        return [s.strip() for s in self.skills.split(",") if s.strip()]
