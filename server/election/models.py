from django.db import models


class Election(models.Model):
    # TODO: Confirm election statuses and lifecycle rules
    class Status(models.TextChoices):
        DRAFT = "draft", "Draft"
        OPEN = "open", "Open"
        CLOSED = "closed", "Closed"
        PUBLISHED = "published", "Published"

    title = models.CharField(max_length=200)
    scheduled_at = models.DateTimeField()

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.DRAFT,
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

    # TODO: Validate timestamp consistency with election status.
    # TODO: Implement and enforce valid election status transitions.

    def __str__(self):
        return self.title


class CommitteePosition(models.Model):
    code = models.CharField(max_length=30, unique=True)
    name = models.CharField(max_length=100, unique=True)

    class Meta:
        db_table = "committee_position"

    def __str__(self):
        return self.name


class ElectionPosition(models.Model):
    # TODO: Confirm organisational levels and sub-branch treatment
    class Level(models.TextChoices):
        NATIONAL = "national", "National"
        BRANCH = "branch", "Branch"

    # TODO: Confirm electorate types and voting eligibility rules
    class Electorate(models.TextChoices):
        ALL_MEMBERS = "all_members", "All Members"
        BRANCH_MEMBERS = "branch_members", "Branch Members"

    election = models.ForeignKey(
        Election,
        on_delete=models.PROTECT,
        related_name="positions",
    )

    # Reusable committee role
    committee_position = models.ForeignKey(
         CommitteePosition,
         on_delete=models.PROTECT,
         related_name="election_positions",
    )

    # Organisational level of the position
    level = models.CharField(
        max_length=20,
        choices=Level.choices,
    )

    # Branch or sub-branch associated with the position
    # TODO: Enable once the members app is merged
    # TODO: Confirm support for hierarchical branches,
    # EX: VIC branch and Geelong sub-branch
    # branch = models.ForeignKey(
    #     "members.Branch",
    #     on_delete=models.PROTECT,
    #     null=True,
    #     blank=True,
    # )

    # Optional position-specific display label
    label = models.CharField(
        max_length=150,
        blank=True,
        default="",
    )

    # Group of members eligible to vote
    electorate = models.CharField(
        max_length=20,
        choices=Electorate.choices,
    )

    # Number of candidates that can be elected
    seats_available = models.PositiveIntegerField(default=1)

    # Display sequence within the election
    display_order = models.PositiveIntegerField()

    class Meta:
        db_table = "election_position"
        ordering = ["display_order", "id"]

        constraints = [
            # Each contested position must have at least one seat.
            models.CheckConstraint(
                condition=models.Q(seats_available__gt=0),
                name="election_position_positive_seats",
            ),
        ]

    # TODO: Confirm consistency rules between level, branch
    # and electorate.

    # TODO: Confirm whether electorate scope requires a separate
    # branch reference.

    # TODO: Confirm whether functional responsibilities are elected
    # separately or assigned after the election.

    # TODO: Confirm position uniqueness requirements.

    def __str__(self):
        return self.label or self.committee_position.name
