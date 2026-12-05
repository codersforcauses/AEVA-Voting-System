from django.contrib.auth import authenticate
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.db.models import ProtectedError
from django.test import TestCase

from .models import Branch, Member, MemberRole


class BranchModelTests(TestCase):
    def setUp(self):
        self.branch = Branch.objects.create(code="WA", name="Western Australia")

    def test_str_returns_code(self):
        self.assertEqual(str(self.branch), "WA")

    def test_code_unique(self):
        with self.assertRaises(IntegrityError), transaction.atomic():
            Branch.objects.create(code="WA", name="Other")

    def test_name_unique(self):
        with self.assertRaises(IntegrityError), transaction.atomic():
            Branch.objects.create(code="XX", name="Western Australia")

    def test_code_normalised_on_save(self):
        branch = Branch.objects.create(code=" nsw ", name="New South Wales")
        self.assertEqual(branch.code, "NSW")

    def test_ordering_by_code(self):
        Branch.objects.create(code="VIC", name="Victoria")
        Branch.objects.create(code="NSW", name="New South Wales")
        codes = list(Branch.objects.values_list("code", flat=True))
        self.assertEqual(codes, ["NSW", "VIC", "WA"])


class MemberModelTests(TestCase):
    def setUp(self):
        self.branch = Branch.objects.create(code="WA", name="Western Australia")
        self.member = Member.objects.create(
            email="jane@example.com",
            full_name="Jane Doe",
            branch=self.branch,
        )

    def test_str_returns_full_name_and_email(self):
        self.assertEqual(str(self.member), "Jane Doe jane@example.com")

    def test_defaults(self):
        self.assertEqual(self.member.role, MemberRole.VOTER)
        self.assertFalse(self.member.is_eligible)
        self.assertTrue(self.member.is_active)

    def test_email_unique(self):
        with self.assertRaises(IntegrityError), transaction.atomic():
            Member.objects.create(email="jane@example.com", full_name="Other")

    def test_email_unique_case_insensitive(self):
        # objects.create() skips the manager's lowercasing, so only the
        # Lower("email") constraint can reject this.
        with self.assertRaises(IntegrityError), transaction.atomic():
            Member.objects.create(email="JANE@example.com", full_name="Other")

    def test_branch_optional(self):
        member = Member.objects.create(email="john@example.com", full_name="John Doe")
        self.assertIsNone(member.branch)

    def test_branch_related_name(self):
        self.assertIn(self.member, self.branch.members.all())

    def test_branch_delete_protected(self):
        with self.assertRaises(ProtectedError):
            self.branch.delete()

    def test_invalid_role_fails_validation(self):
        self.member.role = "bogus"
        with self.assertRaises(ValidationError):
            self.member.full_clean()

    def test_member_with_password_can_authenticate_by_email(self):
        Member.objects.create_user(
            email="staff@example.com", full_name="Staff", password="S0me-long-pass!"
        )
        member = authenticate(email="staff@example.com", password="S0me-long-pass!")
        self.assertIsNotNone(member)
        self.assertEqual(member.email, "staff@example.com")

    def test_passwordless_member_cannot_authenticate(self):
        Member.objects.create_user(email="voter@example.com", full_name="Voter")
        self.assertIsNone(authenticate(email="voter@example.com", password=""))
        self.assertIsNone(authenticate(email="voter@example.com", password="anything"))


class MemberManagerTests(TestCase):
    def test_create_user_sets_unusable_password(self):
        member = Member.objects.create_user(email="jane@example.com", full_name="Jane Doe")
        self.assertFalse(member.has_usable_password())

    def test_create_user_lowercases_email(self):
        member = Member.objects.create_user(email="Jane@EXAMPLE.com", full_name="Jane Doe")
        self.assertEqual(member.email, "jane@example.com")

    def test_create_user_defaults(self):
        member = Member.objects.create_user(email="jane@example.com", full_name="Jane Doe")
        self.assertEqual(member.role, MemberRole.VOTER)
        self.assertFalse(member.is_staff)
        self.assertFalse(member.is_superuser)
        self.assertFalse(member.is_eligible)
        self.assertTrue(member.is_active)

    def test_create_user_with_password(self):
        member = Member.objects.create_user(
            email="jane@example.com", full_name="Jane Doe", password="S0me-long-pass!"
        )
        self.assertTrue(member.has_usable_password())
        self.assertTrue(member.check_password("S0me-long-pass!"))

    def test_create_user_requires_email(self):
        with self.assertRaises(ValueError):
            Member.objects.create_user(email="", full_name="No Email")

    def test_create_superuser_flags(self):
        admin = Member.objects.create_superuser(
            email="admin@example.com", full_name="Admin", password="S0me-long-pass!"
        )
        self.assertTrue(admin.is_staff)
        self.assertTrue(admin.is_superuser)
        self.assertEqual(admin.role, MemberRole.ADMIN)
        self.assertTrue(admin.has_usable_password())
        self.assertTrue(admin.check_password("S0me-long-pass!"))

    def test_create_superuser_requires_password(self):
        with self.assertRaises(ValueError):
            Member.objects.create_superuser(email="admin@example.com", full_name="Admin")
        self.assertFalse(Member.objects.filter(email="admin@example.com").exists())
