from django.db import models


class Branch(models.Model):
    code=models.CharField(max_length=10,unique=True,help_text="e.g. NSW,VIC,QLD,WA")
    name=models.CharField(max_length=100,unique=True,help_text="Full name,e.g: New South Wales")

    def __str__(self):
        return self.code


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

