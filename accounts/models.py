from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """Project user. Extends Django's User class with username, email, password, and type of user
    AbstractUser makes it extendable. 3 roles, Job seeker, recruiter, and admin
    """

    class Role(models.TextChoices):
        JOB_SEEKER = "job_seeker", "Job Seeker"
        RECRUITER = "recruiter", "Recruiter"
        ADMIN = "admin", "Administrator"
    ## These are the only possible textchoices for allowed roles. 

    role = models.CharField(
        max_length=20,
        choices=Role.choices,
        default=Role.JOB_SEEKER,
    )
    ## the role, default is the job seeker



    @property
    def is_job_seeker(self) -> bool:
        return self.role == self.Role.JOB_SEEKER

    @property
    def is_recruiter(self) -> bool:
        return self.role == self.Role.RECRUITER

    @property
    def is_admin_role(self) -> bool:
        return self.role == self.Role.ADMIN

    ## ^^ basic helper methods that return if you are a certain role

    ## superusers are always Administrators, so createsuperuser accounts don't start as job seekers
    def save(self, *args, **kwargs):
        if self.is_superuser:
            self.role = self.Role.ADMIN
        super().save(*args, **kwargs)

    def __str__(self) -> str: ## return string versino
        return f"{self.username} ({self.get_role_display()})"
