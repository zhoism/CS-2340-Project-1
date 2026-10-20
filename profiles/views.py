from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.core.exceptions import PermissionDenied, ValidationError
from django.shortcuts import redirect, render
from .forms import ProfileForm, EducationForm, WorkExperienceForm, PrivacySettingsForm, NameForm, ProjectForm, CandidateSearchForm, CandidateEmailForm
from .models import JobSeekerProfile, Education, WorkExperience, Project
from django.shortcuts import get_object_or_404
from django.conf import settings as django_settings
from django.core.mail import EmailMessage
from django.core.validators import validate_email
from django.views.decorators.http import require_http_methods
from accounts.models import User
import smtplib

def recruiter_required(view):
    """Only logged-in recruiters can see this; everyone else redirected to login."""
    return login_required(user_passes_test(lambda u: u.is_recruiter)(view))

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
        name_form = NameForm(request.POST, instance=request.user)
        form = ProfileForm(request.POST, request.FILES, instance=profile)
        if form.is_valid() and name_form.is_valid():
            name_form.save()
            form.save()
            messages.success(request, "Profile saved.")
            return redirect("profiles:view")
    else:
        name_form = NameForm(instance=request.user)
        form = ProfileForm(instance=profile)

    return render(request, "profiles/edit_profile.html", {
        "name_form": name_form,
        "form": form,
        "education_entries": profile.education_entries.all(),
        "work_entries": profile.work_entries.all(),
        "project_entries": profile.project_entries.all(),
        "education_form": EducationForm(),
        "experience_form": WorkExperienceForm(),
        "project_form": ProjectForm(),
        
    })


#Add a new block for education and experience and projects
@login_required
def add_education(request):
    profile, created = JobSeekerProfile.objects.get_or_create(user=request.user)
    if request.method == "POST":
        form = EducationForm(request.POST)
        if form.is_valid():
            entry = form.save(commit=False)
            entry.profile = profile
            entry.save()
            return redirect("profiles:edit")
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
            return redirect("profiles:edit")
    else:
        form = WorkExperienceForm()
    return render(request, "profiles/edit_profile.html", {
        "form": ProfileForm(instance=profile),
        "education_entries": profile.education_entries.all(),
        "work_entries": profile.work_entries.all(),
        "education_form": EducationForm(),
        "experience_form": form,
    })
@login_required
def add_project(request):
    profile, created = JobSeekerProfile.objects.get_or_create(user=request.user)
    if request.method == "POST":
        form = ProjectForm(request.POST)
        if form.is_valid():
            entry = form.save(commit=False)
            entry.profile = profile
            entry.save()
            return redirect("profiles:edit")
    else:
        form = ProjectForm()
    return redirect("profiles:edit")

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

@login_required
def edit_project(request, id):
    project = get_object_or_404(Project, pk=id, profile__user=request.user)
    if request.method == "POST":
        form = ProjectForm(request.POST, instance=project)
        if form.is_valid():
            form.save()
            return redirect("profiles:edit")
    else:
        form = ProjectForm(instance=project)
    return render(request, "profiles/edit_project.html", {"form": form})

@login_required
def delete_project(request, id):
    project = get_object_or_404(Project, pk=id, profile__user=request.user)
    project.delete()
    return redirect("profiles:edit")



#privacy 
@login_required
def settings(request):
    profile, created = JobSeekerProfile.objects.get_or_create(user=request.user)
    if request.method == "POST":
        form = PrivacySettingsForm(request.POST, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, "Settings saved.")
            return redirect("profiles:settings")
    else:
        form = PrivacySettingsForm(instance=profile)
    return render(request, "profiles/settings.html", {"form": form})

#search for candidates
@login_required
@recruiter_required
def candidate_search(request):
    form = CandidateSearchForm(request.GET or None)
    # Filter base queryset so only job seekers are retrieved
    candidates = JobSeekerProfile.objects.filter(user__role="job_seeker", user__is_active=True)

    if form.is_valid():
        candidates = form.filter_queryset(candidates)

    context = {
        'form': form,
        'candidates': candidates,
    }
    return render(request, 'profiles/candidates.html', context)

@recruiter_required
@require_http_methods(["GET", "POST"])
def email_candidate(request, user_id):
    candidate = get_object_or_404(
        User, pk=user_id, role=User.Role.JOB_SEEKER, is_active=True
    )

    try:
        validate_email(candidate.email)
    except ValidationError:
        messages.error(request, "This candidate does not have a valid email address.")
        return redirect("profiles:candidate_search")
    if request.method == "POST":
        form = CandidateEmailForm(request.POST)
        if form.is_valid():
            try:
                validate_email(request.user.email)
            except ValidationError:
                form.add_error(None, "Please add a valid email to your account before sending.")
            else:
                email = EmailMessage(
                    subject=form.cleaned_data["subject"],
                    body=form.cleaned_data["message"],
                    from_email=django_settings.DEFAULT_FROM_EMAIL,
                    to=[candidate.email],
                    reply_to=[request.user.email],
                )
                try:
                    sent = email.send(fail_silently=False)
                    if sent:
                        messages.success(request, "Email sent successfully.")
                        return redirect("profiles:candidate_search")
                    else:
                        form.add_error(None, "Failed to send email. Please try again later.")
                except (smtplib.SMTPException, OSError):
                    form.add_error(None, "Failed to send email. Please try again.")
    else:
        form = CandidateEmailForm()
    return render(request, "profiles/email_candidate.html", {"form": form, "candidate": candidate})

@login_required
def candidate_profile(request, user_id):
    viewer = request.user
    is_admin = viewer.is_superuser or viewer.is_admin_role
    if not (viewer.is_recruiter or is_admin):
        raise PermissionDenied

    filters = {"user__id": user_id}
    if not is_admin:
        filters["user__role"] = User.Role.JOB_SEEKER
        filters["user__is_active"] = True

    profile = get_object_or_404(JobSeekerProfile, **filters)
    return render(request, "profiles/view_profile.html", {"profile": profile})