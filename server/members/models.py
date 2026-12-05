from django.db import models
from django.db.models.functions import Upper, Lower


class Branch(models.Model):
    class Meta:
        ordering = ['code']
        constraints = [
            models.UniqueConstraint(
                Upper("code"),
                name="unique_upper_code",
                violation_error_message="A branch with this code already exists."
            )
        ]

    code = models.CharField(max_length=10, help_text="Short uppercase code (e.g. NSW, VIC, QLD, WA)")
    name = models.CharField(max_length=100, unique=True, help_text="Full branch name (e.g. New South Wales)")

    def save(self, *args, **kwargs):
        # Strip code whitespace and convert to uppercase
        self.code = self.code.strip().upper()
        super().save(*args, **kwargs)

    def __str__(self):
        return self.code


class MemberRole(models.TextChoices):
    OBSERVER = "observer"
    VOTER = "voter"
    CHAIR = "chair"
    ADMIN = "admin"


class Member(models.Model):
    class Meta:
        constraints = [
            models.UniqueConstraint(
                Lower("email"),
                name="unique_email",
                violation_error_message="A member with this email already exists."
            ),
            models.CheckConstraint(
                condition=models.Q(role__in=MemberRole.values),
                name="order_status_valid",
            ),
        ]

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

    def __str__(self):
        return f"{self.full_name} {self.email}"
