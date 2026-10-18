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
        fields = [ "show_location", "show_headline","show_skills","show_bio","show_education","show_experience","show_projects","show_links"]

        labels = {
            "show_location": "Show location to recruiters",
            "show_headline": "Show headline to recruiters",
            "show_skills": "Show skills to recruiters",
            "show_bio": "Show biography to recruiters",
            "show_education": "Show education to recruiters",
            "show_experience": "Show work experience to recruiters",
            "show_projects": "Show projects to recruiters",
            "show_links": "Show links to recruiters",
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


class ProjectForm(forms.ModelForm):
    class Meta:
        model = Project
        fields = ["name", "description", "link"]


class CandidateSearchForm(forms.Form):
    skills = forms.CharField(required=False, label="Skills")
    location = forms.CharField(required=False, label="Location")
    projects = forms.CharField(required=False, label="Projects")

    def filter_queryset(self, queryset):
        if not self.is_valid():
            return queryset

        skills = self.cleaned_data.get("skills")
        location = self.cleaned_data.get("location")
        projects = self.cleaned_data.get("projects")

        if skills:
            queryset = queryset.filter(show_skills = True, skills__icontains=skills)

        if location:
            queryset = queryset.filter(show_location = True, location__icontains=location)

        if projects:
            queryset = queryset.filter(show_projects=True, project_entries__name__icontains=projects)

        return queryset.distinct()

class CandidateEmailForm(forms.Form):
    subject = forms.CharField(max_length=200)
    message = forms.CharField(
        max_length=5000,
        widget=forms.Textarea
    )

    def clean_subject(self):
        subject = self.cleaned_data["subject"]
        if "\r" in subject or "\n" in subject:
            raise forms.ValidationError("Subject cannot contain new lines.")
        return subject