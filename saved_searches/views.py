from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.http import QueryDict
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from accounts.models import User
from profiles.forms import CandidateSearchForm
from profiles.models import JobSeekerProfile

from .forms import SavedSearchForm
from .models import SavedSearch


## only logged-in recruiters have saved searches; everyone else is sent to login
def recruiter_required(view):
    return login_required(user_passes_test(lambda u: u.is_recruiter)(view))


## every active job seeker who matches this saved search right now
## same base queryset and same CandidateSearchForm as the Candidates page, so privacy settings are respected too
def matching_candidates(search):
    candidates = JobSeekerProfile.objects.filter(
        user__role=User.Role.JOB_SEEKER, user__is_active=True
    ).select_related("user")
    form = CandidateSearchForm(QueryDict(search.query))
    return form.filter_queryset(candidates)


## the matches the recruiter hasn't been shown yet; used by the pages below and by the home page alert
def new_matches(search):
    return matching_candidates(search).exclude(pk__in=search.seen_candidates.values("pk"))


# ---------- story 16: saved candidate searches ----------

## the saved searches page: every search with how many new candidates match it
@recruiter_required
def search_list(request):
    rows = []
    for search in request.user.saved_searches.all():
        rows.append({"search": search, "new_count": new_matches(search).count()})
    return render(request, "saved_searches/list.html", {"rows": rows})


## "Save this search" on the Candidates page. query is the filters from that page's url
## everyone who matches right now counts as already seen, so only candidates who match later show up as new
## require_POST: only a button click can do this, not just visiting the url
@recruiter_required
@require_POST
def search_save(request):
    form = SavedSearchForm(request.POST)
    if not form.is_valid():
        for errors in form.errors.values():
            for error in errors:
                messages.error(request, error)
        return redirect("profiles:candidate_search")

    search = form.save(commit=False)
    search.recruiter = request.user
    search.save()
    search.seen_candidates.set(matching_candidates(search))

    messages.success(request, f'Saved search "{search.name}".')
    return redirect("saved_searches:list")


## the results for one saved search, new candidates first and tagged "New"
## opening it marks every match as seen, so the tags and the home page alert go away
## filtering on request.user means you can only open your own searches
@recruiter_required
def search_run(request, pk):
    search = get_object_or_404(SavedSearch, pk=pk, recruiter=request.user)

    candidates = list(matching_candidates(search))
    new_ids = set(new_matches(search).values_list("pk", flat=True))
    candidates.sort(key=lambda candidate: candidate.pk not in new_ids)   ## new ones first (the sort is stable)

    search.seen_candidates.add(*candidates)
    return render(request, "saved_searches/run.html", {
        "search": search,
        "candidates": candidates,
        "new_ids": new_ids,
    })


## deletes a saved search, only if it's yours
@recruiter_required
@require_POST
def search_delete(request, pk):
    search = get_object_or_404(SavedSearch, pk=pk, recruiter=request.user)
    search.delete()
    messages.success(request, f'Deleted "{search.name}".')
    return redirect("saved_searches:list")
