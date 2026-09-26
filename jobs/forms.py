from django import forms

from .models import Job


class JobForm(forms.ModelForm):
    class Meta:
        model = Job
        fields = [
            "title", "company", "description", "skills", "location",
            "remote_type", "salary_min", "salary_max", "salary_period",
            "visa_sponsorship",
        ]

    def clean(self): ## rejects a minimum salary that is greater than the maximum
        data = super().clean()
        lo, hi = data.get("salary_min"), data.get("salary_max")
        if lo is not None and hi is not None and lo > hi:
            self.add_error("salary_max", "Maximum must be at least the minimum.")
        return data