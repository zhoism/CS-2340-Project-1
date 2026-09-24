from django import forms
from .models import JobSeekerProfile
class ProfileForm(forms.ModelForm):
    class Meta:
        #Meta is a container for configurations
        # model = JobSeekerProfile says which model the form is for.
        #fields = [xyz] lists which model fields to ask the user about. Each one becomes an input box.
        model = JobSeekerProfile
        fields = ["pfp", "headline", "bio", "skills", "education", "experience",
                  "github_url", "linkedin_url", "portfolio_url"]