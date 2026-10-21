from django import forms
from django.http import QueryDict
from django.utils.http import urlencode

from profiles.forms import CandidateSearchForm

from .models import SavedSearch


## the "Save this search" box on the Candidates page; the view fills in the recruiter
class SavedSearchForm(forms.ModelForm):
    class Meta:
        model = SavedSearch
        fields = ["name", "query"]
        widgets = {"query": forms.HiddenInput()}
        error_messages = {
            "name": {"required": "Give your search a name."},
            "query": {"required": "Pick at least one filter before saving a search."},
        }

    ## run the filters through the real candidate search form, so only valid filters get saved
    ## blank filters are dropped, and a search with no filters at all is rejected
    def clean_query(self):
        search_form = CandidateSearchForm(QueryDict(self.cleaned_data["query"]))
        if not search_form.is_valid():
            raise forms.ValidationError("Those search filters aren't valid.")

        filters = {key: value for key, value in search_form.cleaned_data.items() if value}
        if not filters:
            raise forms.ValidationError("Pick at least one filter before saving a search.")
        return urlencode(filters)
