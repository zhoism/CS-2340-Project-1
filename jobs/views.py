from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from .forms import JobForm, JobSearchForm
from .models import Job
from django.urls import reverse
from reports.models import Report

def recruiter_required(view):
    """Only logged-in recruiters can see this; everyone else redirected to login."""
    return login_required(user_passes_test(lambda u: u.is_recruiter)(view))


## admins moderate jobs. superusers can too, so the site owner is never locked out
def is_moderator(user):
    if not user.is_authenticated:
        return False
    if user.is_admin_role:
        return True
    if user.is_superuser:
        return True
    return False


## same idea as recruiter_required, but for moderators
def moderator_required(view):
    return login_required(user_passes_test(is_moderator)(view))


## after a button click, go back to the page the button was on
## only follow it if it points to our own site, otherwise go to the fallback page
def back_to(request, fallback):
    next_page = request.POST.get("next")
    if not next_page:
        return redirect(fallback)

    our_site = request.get_host()
    is_safe = url_has_allowed_host_and_scheme(next_page, allowed_hosts={our_site})
    if not is_safe:
        return redirect(fallback)

    return redirect(next_page)


@recruiter_required
def my_jobs(request):  # returns all of a recruiter's jobs
    jobs = request.user.jobs.all()
    return render(request, "jobs/my_jobs.html", {"jobs": jobs})


@recruiter_required
def job_create(request): ##Calls JobForm to create a job with the fields
    form = JobForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        job = form.save(commit=False)
        job.posted_by = request.user
        job.save()
        messages.success(request, "Job posted.")
        return redirect("jobs:detail", pk=job.pk)
    return render(request, "jobs/job_form.html", {"form": form, "is_edit": False})


@recruiter_required
def job_edit(request, pk): 
    job = get_object_or_404(Job, pk=pk, posted_by=request.user) # pull form only if you posted it
    form = JobForm(request.POST or None, instance=job) ## build jobform from existing job
    if request.method == "POST" and form.is_valid():  ## if saved and valid form
        form.save()
        messages.success(request, "Job updated.")
        return redirect("jobs:detail", pk=job.pk) #redirect to job page
    return render(request, "jobs/job_form.html", {"form": form, "is_edit": True, "job": job}) #shows the form if not succesful, either empty or with error messagre


@login_required
def job_detail(request, pk): #gets job detail by job id
    job = get_object_or_404(Job, pk=pk)

    ## removed jobs are hidden, except from the recruiter who posted it and moderators
    if job.status == Job.Status.REMOVED:
        is_owner = job.posted_by == request.user
        if not is_owner and not is_moderator(request.user):
            raise Http404

    ## if this seeker already applied, the page shows "Applied" instead of the Apply link
    already_applied = job.applications.filter(applicant=request.user).exists()
    ## story 10: shows "In cart" instead of the Add to cart button
    in_cart = job.saved_by.filter(user=request.user).exists()

    context = {
        "job": job,
        "can_moderate": is_moderator(request.user),  ## shows the remove/restore buttons
        "already_applied": already_applied,
        "in_cart": in_cart,
    }
    return render(request, "jobs/job_detail.html", context)


# ---------- story 22: moderation ----------

## lists every job on the site for admins
## ?status=removed (or active, closed) in the url shows only that status
@moderator_required
def moderate_jobs(request):
    jobs = Job.objects.all()

    status = request.GET.get("status")
    if status in Job.Status.values:
        jobs = jobs.filter(status=status)

    context = {
        "jobs": jobs,
        "status": status,
        "statuses": Job.Status.choices,
    }
    return render(request, "jobs/moderate.html", context)


## hides a job. the row is kept (not deleted) so it can be restored
## require_POST: only a button click can do this, not just visiting the url
@moderator_required
@require_POST
def job_remove(request, pk):
    job = get_object_or_404(Job, pk=pk)
    job.status = Job.Status.REMOVED
    job.save()
    Report.close_review_reports(job=job, status=Report.Status.ACTION_TAKEN)

    messages.success(request, f'Removed "{job.title}".')
    return back_to(request, "jobs:moderate")


## undoes a remove, the job goes back to active
@moderator_required
@require_POST
def job_restore(request, pk):
    job = get_object_or_404(Job, pk=pk)
    job.status = Job.Status.ACTIVE
    job.save()

    messages.success(request, f'Restored "{job.title}".')
    return back_to(request, "jobs:moderate")

# ---------- story 2: job search ----------
## display and filter active job postings
@login_required
def job_search(request):
    ## recruiters don't search jobs, they manage their own postings instead
    if request.user.is_recruiter:
        return redirect("jobs:mine")

    form = JobSearchForm(request.GET or None)
    jobs = Job.objects.filter(status=Job.Status.ACTIVE)

    if form.is_valid():
        jobs = form.filter_queryset(jobs)
    mappable = jobs.filter(status = Job.Status.ACTIVE, latitude__isnull=False, longitude__isnull=False)
    job_data = []
    for job in mappable: 
        job_data.append({
        'id':job.id,
        'title':job.title, 
        'company':job.company, 
        'location': job.location,
        'remote_type': job.get_remote_type_display(),
        'lat': job.latitude,                    
        'lng': job.longitude,
        'url': reverse('jobs:detail', args=[job.id]),
        })
        

    return render(request, "jobs/job_search.html", {
        "form": form,
        "jobs": jobs,
        "jobs_data": job_data,
    })