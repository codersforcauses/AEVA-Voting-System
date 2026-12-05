from django import forms
from django.contrib import admin
from django.contrib.auth import password_validation
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.forms import UserChangeForm
from django.core.exceptions import ValidationError

from .models import Branch, Member


@admin.register(Branch)
class BranchAdmin(admin.ModelAdmin):
    list_display = ("code", "name")
    search_fields = ("code", "name")
    ordering = ("code",)


class MemberCreationForm(forms.ModelForm):
    """
    Add form for members in Django Admin.

    Regular members are passwordless, so they always get an unusable password.
    Staff members need a password to log in to Django Admin.
    """

    password1 = forms.CharField(
        label="Password",
        required=False,
        strip=False,
        widget=forms.PasswordInput(attrs={"autocomplete": "new-password"}),
        help_text="Required for staff only. Leave blank for regular members.",
    )
    password2 = forms.CharField(
        label="Password confirmation",
        required=False,
        strip=False,
        widget=forms.PasswordInput(attrs={"autocomplete": "new-password"}),
    )

    class Meta:
        model = Member
        fields = ("email", "full_name", "role", "branch", "is_eligible", "is_staff")

    def clean(self):
        cleaned_data = super().clean()
        password1 = cleaned_data.get("password1")
        password2 = cleaned_data.get("password2")

        if cleaned_data.get("is_staff"):
            if not password1:
                self.add_error("password1", "Staff members need a password to log in to Django Admin.")
            elif password1 != password2:
                self.add_error("password2", "The two password fields didn't match.")
        elif password1 or password2:
            self.add_error("password1", "Regular members log in without a password. Leave this blank.")

        return cleaned_data

    def _post_clean(self):
        # Validate the password after the instance is populated, so similarity
        # checks can compare it against the member's email and name.
        super()._post_clean()
        password = self.cleaned_data.get("password1")
        if password and self.cleaned_data.get("is_staff"):
            try:
                password_validation.validate_password(password, self.instance)
            except ValidationError as error:
                self.add_error("password1", error)

    def save(self, commit=True):
        member = super().save(commit=False)
        if member.is_staff:
            member.set_password(self.cleaned_data["password1"])
        else:
            member.set_unusable_password()
        if commit:
            member.save()
            self.save_m2m()
        return member


class MemberChangeForm(UserChangeForm):
    class Meta:
        model = Member
        fields = (
            "email",
            "password",
            "full_name",
            "role",
            "branch",
            "is_eligible",
            "is_active",
            "is_staff",
            "is_superuser",
            "groups",
            "user_permissions",
        )


@admin.register(Member)
class MemberAdmin(UserAdmin):
    form = MemberChangeForm
    add_form = MemberCreationForm

    list_display = ("email", "full_name", "role", "branch", "is_eligible", "is_active", "is_staff")
    list_filter = ("role", "branch", "is_eligible", "is_active", "is_staff", "is_superuser")
    search_fields = ("email", "full_name")
    ordering = ("email",)
    readonly_fields = ("last_login",)

    fieldsets = (
        (None, {"fields": ("email", "password")}),
        ("Profile", {"fields": ("full_name", "role", "branch", "is_eligible")}),
        (
            "Permissions",
            {"fields": ("is_active", "is_staff", "is_superuser", "groups", "user_permissions")},
        ),
        ("Important dates", {"fields": ("last_login",)}),
    )

    add_fieldsets = (
        (
            None,
            {
                "classes": ("wide",),
                "fields": ("email", "full_name", "role", "branch", "is_eligible"),
            },
        ),
        (
            "Admin access",
            {
                "classes": ("wide",),
                "description": "Only staff can log in to Django Admin, and they need a password.",
                "fields": ("is_staff", "password1", "password2"),
            },
        ),
    )
