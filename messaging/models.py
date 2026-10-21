from django.conf import settings
from django.db import models


## story 14: one row = one message between a recruiter and a job seeker
## a conversation is just all the Message rows between two users, so it stays saved after logging out
class Message(models.Model):

    sender = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="sent_messages",       ## lets you write request.user.sent_messages.all()
    )
    recipient = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="received_messages",   ## lets you write request.user.received_messages.all()
    )
    body = models.TextField()
    read = models.BooleanField(default=False)   ## becomes True when the recipient opens the conversation
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at", "id"]   ## oldest first, so a conversation reads top to bottom

    def __str__(self):
        return f"{self.sender} to {self.recipient}: {self.body[:30]}"
