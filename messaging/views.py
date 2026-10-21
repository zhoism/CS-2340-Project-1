from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.db.models import Count, Q
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render

from accounts.models import User

from .forms import MessageForm
from .models import Message


## only recruiters and job seekers message each other; admins are sent to login
def messaging_required(view):
    return login_required(user_passes_test(lambda u: u.is_recruiter or u.is_job_seeker)(view))


# ---------- story 14: messaging ----------

## the inbox: one row per person you've talked to, newest conversation first
## unread is how many of their messages you haven't opened yet
@messaging_required
def inbox(request):
    all_messages = (Message.objects
                    .filter(Q(sender=request.user) | Q(recipient=request.user))
                    .select_related("sender", "recipient")
                    .order_by("-created_at", "-id"))

    ## {sender id: number of unread messages from them}, one query instead of one per conversation
    unread_counts = dict(
        request.user.received_messages.filter(read=False)
        .order_by().values_list("sender").annotate(Count("id"))
    )

    conversations = []
    seen = set()
    for message in all_messages:
        other = message.recipient if message.sender_id == request.user.pk else message.sender
        if other.pk in seen:
            continue   ## newest first, so the first message seen for each person is the latest
        seen.add(other.pk)
        conversations.append({
            "other": other,
            "last_message": message,
            "unread": unread_counts.get(other.pk, 0),
        })

    return render(request, "messaging/inbox.html", {"conversations": conversations})


## one conversation plus the send form. user_id is the other person
## recruiters talk to job seekers and job seekers talk to recruiters, nobody else (anything else is a 404)
## only a recruiter can start a conversation, with an active candidate. a seeker can only open one a recruiter started
## opening the page marks the other person's messages as read
@messaging_required
def conversation(request, user_id):
    other_role = User.Role.JOB_SEEKER if request.user.is_recruiter else User.Role.RECRUITER
    other = get_object_or_404(User, pk=user_id, role=other_role)

    thread = Message.objects.filter(
        Q(sender=request.user, recipient=other) | Q(sender=other, recipient=request.user)
    ).select_related("sender")

    if not thread.exists():
        if not (request.user.is_recruiter and other.is_active):
            raise Http404

    form = MessageForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        ## old conversations with a deactivated account stay readable, but nothing new can be sent
        if not other.is_active:
            messages.error(request, "This account is deactivated, so you can't send it messages.")
            return redirect("messaging:conversation", user_id=other.pk)
        message = form.save(commit=False)
        message.sender = request.user
        message.recipient = other
        message.save()
        return redirect("messaging:conversation", user_id=other.pk)

    request.user.received_messages.filter(sender=other, read=False).update(read=True)
    return render(request, "messaging/conversation.html", {
        "other": other,
        "thread": thread,
        "form": form,
    })
