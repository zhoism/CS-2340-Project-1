from django.contrib import admin
#adding JobSeekerProfile model to admin panel
from .models import JobSeekerProfile
admin.site.register(JobSeekerProfile)
