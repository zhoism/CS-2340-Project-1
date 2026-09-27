from django import forms
from .models import JobSeekerProfile, Education, WorkExperience

class ProfileForm(forms.ModelForm):
    class Meta:
        #Meta is a container for configurations
        # model = JobSeekerProfile says which model the form is for.
        #fields = [xyz] lists which model fields to ask the user about. Each one becomes an input box.
        model = JobSeekerProfile
        fields = ["profile_picture", "headline", "biography", "skills",
                  "github_url", "linkedin_url", "portfolio_url", "show_bio", "show_education",
                    "show_experience", "show_links"]
        labels = {
            "skills": "Skills (separate with commas)",
        }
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