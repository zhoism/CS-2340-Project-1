from django.urls import path

from . import views

# Namespace: refer to these as "messaging:inbox", "messaging:conversation"
app_name = "messaging"

urlpatterns = [
    # /messaging/ is the logged-in user's inbox
    path("", views.inbox, name="inbox"),
    # /messaging/5/ is the conversation with user 5, with the send form
    path("<int:user_id>/", views.conversation, name="conversation"),
]
