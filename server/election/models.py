from django.db import models


class Election(models.Model):
    # TODO: Confirm election statuses and lifecycle rules
    class Status(models.TextChoices):
        DRAFT = "draft", "Draft"
        SCHEDULED = "scheduled", "Scheduled"
        OPEN = "open", "Open"
        CLOSED = "closed", "Closed"

    title = models.CharField(max_length=200)
    scheduled_at = models.DateTimeField()

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
    )

    opened_at = models.DateTimeField(null=True, blank=True)
    closed_at = models.DateTimeField(null=True, blank=True)
    quorum_required = models.PositiveIntegerField(null=True, blank=True)

    class Meta:
        db_table = "election"

        constraints = [
            models.CheckConstraint(
                condition=(
                    # Allow elections that have not yet closed
                    models.Q(closed_at__isnull=True)
                    | (
                        # Require opened_at is not null if closed_at is set
                        models.Q(opened_at__isnull=False)
                        # Ensure that closed_at is after opened_at
                        & models.Q(closed_at__gt=models.F("opened_at"))
                    )
                ),
                name="election_valid_closing_time",
            ),
        ]

    def __str__(self):
        return self.title
