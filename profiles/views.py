from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render

from .forms import ProfileForm
from .models import JobSeekerProfile

#takes http request by server than renders the html template, creates a dictionary for that profile
@login_required
def view_profile(request):
    profile, created = JobSeekerProfile.objects.get_or_create(user=request.user)
    return render(request, 'profiles/view_profile.html', {"profile": profile})

@login_required
#profile: gets users profile or created: creates a new profile
#if POST: user submitted form, sending data. else GET: user just opened the page, get profile.
def edit_profile(request):
    profile, created = JobSeekerProfile.objects.get_or_create(user=request.user)

    if request.method == "POST":
        form = ProfileForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, "Profile saved.")
            return redirect("profiles:view")
    else:
        form = ProfileForm(instance=profile)

    return render(request, "profiles/edit_profile.html", {"form": form})
