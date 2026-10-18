from django import forms
from .models import Job
import math
from geopy.geocoders import Nominatim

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
    DISTANCE_CHOICES = [
        ("", "-- Any distance --"),
        ("10", "Within 10 miles"),
        ("50", "Within 50 miles"),
        ("100", "Within 100 miles"),
        ("500", "Within 500 miles"),
        ]
    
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
    
    distance = forms.ChoiceField(choices=DISTANCE_CHOICES, required=False, label="Distance")
    user_lat = forms.FloatField(required=False, widget=forms.HiddenInput())
    user_lng = forms.FloatField(required=False, widget=forms.HiddenInput())
    ## applies the filters to the active job queryset and returns filtered job list
    def filter_queryset(self, queryset):
        if not self.is_valid():
            return queryset

        data = self.cleaned_data

        if data.get("title"):
            queryset = queryset.filter(title__icontains=data["title"])
        if data.get("skills"):
            queryset = queryset.filter(skills__icontains=data["skills"])
        if data.get("salary_min"):
            queryset = queryset.filter(salary_max__gte=data["salary_min"])
        if data.get("remote_type"):
            queryset = queryset.filter(remote_type=data["remote_type"])
        if data.get("visa_sponsorship"):
            queryset = queryset.filter(visa_sponsorship=True)
        distance = data.get("distance")
        location_text = data.get("location")
        user_lat = data.get("user_lat")
        user_lng = data.get("user_lng")

        origin = None

        if distance:
            if location_text:
                try:
                    result = Nominatim(user_agent="cs2340-job-board").geocode(
                        location_text, timeout=10
                    )
                    if result:
                        origin = (result.latitude, result.longitude)
                except Exception:
                    pass
            elif user_lat is not None and user_lng is not None:
                origin = (user_lat, user_lng)

        if origin:
            max_miles = float(distance)
            origin_lat, origin_lng = origin
            nearby_ids = []
            rad = math.pi / 180

            for job in queryset:
                if job.latitude is None or job.longitude is None:
                    continue
                dlat = (job.latitude - origin_lat) * rad
                dlng = (job.longitude - origin_lng) * rad
                a = (math.sin(dlat / 2) ** 2
                     + math.cos(origin_lat * rad) * math.cos(job.latitude * rad)
                     * math.sin(dlng / 2) ** 2)
                miles = 2 * 3958.8 * math.asin(math.sqrt(a))
                if miles <= max_miles:
                    nearby_ids.append(job.id)

            queryset = queryset.filter(id__in=nearby_ids)
        elif location_text:
            # no distance (or lookup failed): fall back to plain text match
            queryset = queryset.filter(location__icontains=location_text)


        return queryset