from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import Message

User = get_user_model()


class MessagingTests(TestCase):
    def setUp(self):
        self.recruiter = User.objects.create_user(
            username="rita", password="pw-rita-123", role=User.Role.RECRUITER
        )
        self.seeker = User.objects.create_user(username="sid", password="pw-sid-123")

    ## a recruiter can start a conversation with a candidate
    def test_recruiter_can_message_candidate(self):
        self.client.login(username="rita", password="pw-rita-123")
        self.client.post(reverse("messaging:conversation", args=[self.seeker.pk]), {
            "body": "Hi Sid, are you free to chat this week?",
        })

        message = Message.objects.get()
        self.assertEqual(message.sender, self.recruiter)
        self.assertEqual(message.recipient, self.seeker)
        self.assertFalse(message.read)

    ## a seeker can't start a conversation, only reply to one
    def test_seeker_cannot_start_conversation(self):
        self.client.login(username="sid", password="pw-sid-123")
        response = self.client.post(reverse("messaging:conversation", args=[self.recruiter.pk]), {
            "body": "Hello",
        })

        self.assertEqual(response.status_code, 404)
        self.assertEqual(Message.objects.count(), 0)

    ## a seeker can reply once a recruiter has written first
    def test_seeker_can_reply(self):
        Message.objects.create(sender=self.recruiter, recipient=self.seeker, body="Hi Sid")

        self.client.login(username="sid", password="pw-sid-123")
        self.client.post(reverse("messaging:conversation", args=[self.recruiter.pk]), {
            "body": "Hi Rita, yes I am.",
        })

        self.assertTrue(Message.objects.filter(sender=self.seeker, recipient=self.recruiter).exists())

    ## opening a conversation marks the other person's messages as read
    def test_opening_conversation_marks_messages_read(self):
        Message.objects.create(sender=self.recruiter, recipient=self.seeker, body="Hi Sid")

        self.client.login(username="sid", password="pw-sid-123")
        self.client.get(reverse("messaging:conversation", args=[self.recruiter.pk]))

        self.assertTrue(Message.objects.get().read)

    ## recruiters can't message other recruiters
    def test_recruiter_cannot_message_recruiter(self):
        other = User.objects.create_user(
            username="rob", password="pw-rob-123", role=User.Role.RECRUITER
        )
        self.client.login(username="rita", password="pw-rita-123")
        response = self.client.post(reverse("messaging:conversation", args=[other.pk]), {"body": "Hi"})

        self.assertEqual(response.status_code, 404)
        self.assertEqual(Message.objects.count(), 0)

    ## a deactivated candidate can't be messaged
    def test_cannot_message_inactive_candidate(self):
        gone = User.objects.create_user(username="gus", password="pw-gus-123", is_active=False)
        self.client.login(username="rita", password="pw-rita-123")
        response = self.client.post(reverse("messaging:conversation", args=[gone.pk]), {"body": "Hi"})

        self.assertEqual(response.status_code, 404)
        self.assertEqual(Message.objects.count(), 0)

    ## a seeker can't read someone else's conversation
    def test_other_seeker_cannot_read_conversation(self):
        Message.objects.create(sender=self.recruiter, recipient=self.seeker, body="Private")
        User.objects.create_user(username="sam", password="pw-sam-123")

        self.client.login(username="sam", password="pw-sam-123")
        response = self.client.get(reverse("messaging:conversation", args=[self.recruiter.pk]))

        self.assertEqual(response.status_code, 404)

    ## an empty message isn't saved
    def test_empty_message_is_rejected(self):
        self.client.login(username="rita", password="pw-rita-123")
        self.client.post(reverse("messaging:conversation", args=[self.seeker.pk]), {"body": "   "})

        self.assertEqual(Message.objects.count(), 0)

    ## the inbox shows one row per person with the unread count
    def test_inbox_lists_conversations_with_unread_count(self):
        Message.objects.create(sender=self.recruiter, recipient=self.seeker, body="First")
        Message.objects.create(sender=self.recruiter, recipient=self.seeker, body="Second")

        self.client.login(username="sid", password="pw-sid-123")
        response = self.client.get(reverse("messaging:inbox"))

        conversations = response.context["conversations"]
        self.assertEqual(len(conversations), 1)
        self.assertEqual(conversations[0]["other"], self.recruiter)
        self.assertEqual(conversations[0]["last_message"].body, "Second")
        self.assertEqual(conversations[0]["unread"], 2)

    ## admins don't have an inbox
    def test_admin_cannot_open_inbox(self):
        User.objects.create_user(username="ada", password="pw-ada-123", role=User.Role.ADMIN)
        self.client.login(username="ada", password="pw-ada-123")
        response = self.client.get(reverse("messaging:inbox"))

        self.assertEqual(response.status_code, 302)
