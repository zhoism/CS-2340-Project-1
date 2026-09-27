from django import forms
from .models import JobSeekerProfile, Education, WorkExperience, Project
from accounts.models import User

class NameForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ["first_name", "last_name"]

class ProfileForm(forms.ModelForm):
    class Meta:
        #Meta is a container for configurations
        # model = JobSeekerProfile says which model the form is for.
        #fields = [xyz] lists which model fields to ask the user about. Each one becomes an input box.
        model = JobSeekerProfile
        fields = ["profile_picture", "headline", "location", "biography", "skills",
                  "github_url", "linkedin_url", "portfolio_url"]
        labels = {
            "skills": "Skills (separate with commas)",
        }

class PrivacySettingsForm(forms.ModelForm):
    class Meta:
        model = JobSeekerProfile
        fields = ["show_bio", "show_education", "show_experience", "show_links"]

class EducationForm(forms.ModelForm):
    class Meta:
        model = Education
        fields = ["school_name", "major", "description", "start_date", "end_date"]
        widgets = {
            "start_date": forms.DateInput(attrs={"placeholder": "YYYY-MM-DD"}),
            "end_date": forms.DateInput(attrs={"placeholder": "YYYY-MM-DD"}),
        }

class WorkExperienceForm(forms.ModelForm):
    class Meta:
        model = WorkExperience
        fields = ["workplace_name", "title", "description", "start_date", "end_date"]
        widgets = {
            "start_date": forms.DateInput(attrs={"placeholder": "YYYY-MM-DD"}),
            "end_date": forms.DateInput(attrs={"placeholder": "YYYY-MM-DD"}),
        }


class ProjectForm(forms.ModelForm):
    class Meta:
        model = Project
        fields = ["name", "description", "link"]