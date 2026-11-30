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

    email = models.EmailField(max_length=254, unique=True)
    full_name = models.CharField(max_length=200)

    role = models.CharField(max_length=20, choices=MemberRole.choices, default=MemberRole.VOTER)

    branch = models.ForeignKey(
        Branch,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="members",
        related_query_name="member",
    )

    is_eligible = models.BooleanField(default=False, help_text="Is financial or current member")

    is_active = models.BooleanField(default=True, help_text="Can log in")

