from django.contrib.auth.forms import UserCreationForm

from .models import User


class SignUpForm(UserCreationForm):
    """Registration form. Lets a new user pick Job Seeker or Recruiter.

    Administrator is intentionally not offered here; admins are created by
    staff in the Django admin.
    """

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("username", "email", "first_name", "last_name", "role")

    ## django built in form, we have username, email, and role

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["role"].choices = [
            (User.Role.JOB_SEEKER, User.Role.JOB_SEEKER.label),
            (User.Role.RECRUITER, User.Role.RECRUITER.label),
        ]
    ## cannot register to be admin, only done through Django admin