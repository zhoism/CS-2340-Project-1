from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.shortcuts import get_object_or_404, render
from django.views.decorators.http import require_POST

from jobs.models import Job
from jobs.views import back_to

from .models import SavedJob


## only logged-in job seekers get a cart; recruiters and admins are sent to login
def seeker_required(view):
    return login_required(user_passes_test(lambda u: u.is_job_seeker)(view))


# ---------- story 10: job cart ----------

## the cart page: every saved job in one table so the seeker can compare them before applying
## jobs a moderator removed are hidden from seekers everywhere, so they drop out of the cart too
## applied_ids lets the table show "Applied" instead of an Apply link
@seeker_required
def cart(request):
    saved = (request.user.saved_jobs
             .exclude(job__status=Job.Status.REMOVED)
             .select_related("job"))
    applied_ids = set(request.user.applications.values_list("job_id", flat=True))
    return render(request, "cart/cart.html", {"saved": saved, "applied_ids": applied_ids})


## "Add to cart" button on a job's page. only active jobs can be added (closed/removed give a 404)
## get_or_create: clicking it twice still saves the job once
@seeker_required
@require_POST
def add(request, job_id):
    job = get_object_or_404(Job, pk=job_id, status=Job.Status.ACTIVE)
    SavedJob.objects.get_or_create(user=request.user, job=job)
    messages.success(request, f'Added "{job.title}" to your cart.')
    return back_to(request, "cart:index")


## "Remove" button in the cart. filtering on request.user means you can only remove from your own cart
@seeker_required
@require_POST
def remove(request, job_id):
    request.user.saved_jobs.filter(job_id=job_id).delete()
    return back_to(request, "cart:index")
