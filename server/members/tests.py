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
