from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from .forms import ProfileForm, EducationForm, WorkExperienceForm
from .models import JobSeekerProfile, Education, WorkExperience
from django.shortcuts import get_object_or_404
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

    return render(request, "profiles/edit_profile.html", {
        "form": form,
        "education_entries": profile.education_entries.all(),
        "work_entries": profile.work_entries.all(),
        "education_form": EducationForm(),
        "experience_form": WorkExperienceForm(),
    })


#Add a new block for education and experience
@login_required
def add_education(request):
    profile, created = JobSeekerProfile.objects.get_or_create(user=request.user)
    if request.method == "POST":
        form = EducationForm(request.POST)
        if form.is_valid():
            entry = form.save(commit=False)
            entry.profile = profile
            entry.save()
            return redirect("profiles:view")
    else:
        form = EducationForm()
    return render(request, "profiles/edit_profile.html", {
        "form": ProfileForm(instance=profile),
        "education_entries": profile.education_entries.all(),
        "work_entries": profile.work_entries.all(),
        "education_form": form,
        "experience_form": EducationForm(),
    })

@login_required
def add_experience(request):
    profile, created = JobSeekerProfile.objects.get_or_create(user=request.user)
    if request.method == "POST":
        form = WorkExperienceForm(request.POST)
        if form.is_valid():
            entry = form.save(commit=False)
            entry.profile = profile
            entry.save()
            return redirect("profiles:view")
    else:
        form = WorkExperienceForm()
    return render(request, "profiles/edit_profile.html", {
        "form": ProfileForm(instance=profile),
        "education_entries": profile.education_entries.all(),
        "work_entries": profile.work_entries.all(),
        "education_form": EducationForm(),
        "experience_form": form,
    })


# Delete and edit specific educations and experiences
@login_required
def delete_education(request, id):
    education = get_object_or_404(Education, pk=id, profile__user=request.user)
    education.delete()
    return redirect("profiles:edit")

@login_required
def edit_education(request, id):
    education = get_object_or_404(Education, pk=id, profile__user=request.user)
    if request.method == "POST":
        form = EducationForm(request.POST, instance=education)
        if form.is_valid():
            form.save()
            return redirect("profiles:edit")
    else:
        form = EducationForm(instance=education)
    return render(request, "profiles/edit_education.html", {"form": form})

@login_required
def delete_experience(request, id):
    experience = get_object_or_404(WorkExperience, id=id, profile__user=request.user)
    experience.delete()
    return redirect("profiles:edit")

@login_required
def edit_experience(request, id):
    experience = get_object_or_404(WorkExperience, pk=id, profile__user=request.user)
    if request.method == "POST":
        form = WorkExperienceForm(request.POST, instance=experience)
        if form.is_valid():
            form.save()
            return redirect("profiles:edit")
    else:
        form = WorkExperienceForm(instance=experience)
    return render(request, "profiles/edit_education.html", {"form": form})