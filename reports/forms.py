from django import forms
from .models import Report

class ReportForm(forms.ModelForm):
    class Meta:
        model = Report
        fields = ["reason"]
        labels = {"reason": "Why are you reporting this content?"}
        widgets = {"reason": forms.Textarea(attrs={"rows": 4, "placeholder": "Describe the issue"})}
        