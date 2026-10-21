from django import forms
from .models import Message


## the send box on a conversation page; the view fills in sender and recipient
class MessageForm(forms.ModelForm):
    class Meta:
        model = Message
        fields = ["body"]
        labels = {"body": "Message"}
        widgets = {"body": forms.Textarea(attrs={"rows": 4})}
