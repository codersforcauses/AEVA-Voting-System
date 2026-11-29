from django.db import models

#TODO:
class Branch(models.Model):
    pass


# Create your models here.
class Member(models.Model):

    class MemberRole(models.TextChoices):
        OBSERVER = "observer"
        VOTER = "voter"
        CHAIR = "chair"
        ADMIN = "admin"

    email = models.CharField(max_length=254, unique=True)
    full_name = models.CharField(max_length=200)

    role = models.IntegerField(choices=MemberRole, default=MemberRole.VOTER)

    branch = models.ForeignKey(
        Branch,
        related_name=models.CASCADE, #TODO: Confirm that when a branch is deleted that members are too
        related_query_name="member"
    )

    is_eliglble = models.BooleanField(default=False, help_text="Is financial or current member")

    is_active = models.BooleanField(default=True, help_text="Can log in")

