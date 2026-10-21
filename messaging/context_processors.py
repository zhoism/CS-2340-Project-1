## adds unread_message_count to every template so base.html can show it in the nav, like the cart count
## only recruiters and job seekers have an inbox
def unread_messages(request):
    user = request.user
    if user.is_authenticated and (user.is_recruiter or user.is_job_seeker):
        return {"unread_message_count": user.received_messages.filter(read=False).count()}
    return {}
