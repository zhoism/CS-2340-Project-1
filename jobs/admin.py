from django.contrib import admin

from .models import Job


# Registering Job makes it show up at /admin/, so jobs can be created and
# edited in the browser before any of our own pages exist.
@admin.register(Job)
class JobAdmin(admin.ModelAdmin):
    list_display = ("title", "company", "posted_by", "status", "created_at")  # columns on the list page
    list_filter = ("status", "remote_type", "visa_sponsorship")               # sidebar filters
    search_fields = ("title", "company", "skills")                            # search box
