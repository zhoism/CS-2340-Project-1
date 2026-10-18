from django import forms

from .models import Job


class JobForm(forms.ModelForm):
    class Meta:
        model = Job
        fields = [
            "title", "company", "description", "skills", "location",
            "remote_type", "salary_min", "salary_max", "salary_period",
            "visa_sponsorship", "latitude", "longitude"
        ]

        widgets = {"latitude": forms.HiddenInput(), "longitude": forms.HiddenInput()}

    def clean(self): ## rejects a minimum salary that is greater than the maximum
        data = super().clean()
        lo, hi = data.get("salary_min"), data.get("salary_max")
        if lo is not None and hi is not None and lo > hi:
            self.add_error("salary_max", "Maximum must be at least the minimum.")
        return data


class JobSearchForm(forms.Form):
    title = forms.CharField(required=False, label="Job Title")
    skills = forms.CharField(required=False, label="Skills")
    location = forms.CharField(required=False, label="Location")
    salary_min = forms.IntegerField(required=False, label="Minimum Expected Salary")
    remote_type = forms.ChoiceField(
        choices=[("", "-- Any --")] + list(Job.RemoteType.choices),
        required=False,
        label="Remote Option"
    )
    visa_sponsorship = forms.BooleanField(required=False, label="Requires Visa Sponsorship")

    ## applies the filters to the active job queryset and returns filtered job list
    def filter_queryset(self, queryset):
        if not self.is_valid():
            return queryset

        data = self.cleaned_data

        if data.get("title"):
            queryset = queryset.filter(title__icontains=data["title"])
        if data.get("skills"):
            queryset = queryset.filter(skills__icontains=data["skills"])
        if data.get("location"):
            queryset = queryset.filter(location__icontains=data["location"])
        if data.get("salary_min"):
            queryset = queryset.filter(salary_max__gte=data["salary_min"])
        if data.get("remote_type"):
            queryset = queryset.filter(remote_type=data["remote_type"])
        if data.get("visa_sponsorship"):
            queryset = queryset.filter(visa_sponsorship=True)

        return queryset