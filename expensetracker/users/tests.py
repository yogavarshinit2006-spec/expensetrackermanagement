from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import Profile

User = get_user_model()


class UserAccountTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="arilee",
            email="existing@example.com",
            password="GoodPass!901",
        )

    def test_registration_creates_account_profile_and_authenticates_user(self):
        response = self.client.post(
            reverse("users:register"),
            {
                "first_name": "Ari",
                "last_name": "Lee",
                "username": "arilee",
                "email": "ARI@example.com",
                "password1": "StrongPass!892",
                "password2": "StrongPass!892",
            },
        )

        self.assertRedirects(response, reverse("users:dashboard"))
        user = User.objects.get(username="arilee")
        self.assertTrue(user.check_password("StrongPass!892"))
        self.assertEqual(user.email, "ari@example.com")
        self.assertTrue(Profile.objects.filter(user=user).exists())
        self.assertEqual(int(self.client.session["_auth_user_id"]), user.pk)

    def test_registration_rejects_duplicate_email_case_insensitively(self):
        User.objects.create_user(username="first", email="member@example.com", password="GoodPass!901")

        response = self.client.post(
            reverse("users:register"),
            {
                "first_name": "New",
                "last_name": "Member",
                "username": "second",
                "email": "MEMBER@example.com",
                "password1": "StrongPass!892",
                "password2": "StrongPass!892",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "An account with this email already exists.")
        self.assertFalse(User.objects.filter(username="second").exists())

    def test_dashboard_requires_login(self):
        response = self.client.get(reverse("users:dashboard"))

        self.assertRedirects(
            response,
            f"/accounts/login/?next={reverse('users:dashboard')}",
            fetch_redirect_response=False,
        )

    def test_post_logout_redirects_to_external_sign_in(self):
        self.client.force_login(self.user)
        response = self.client.post(reverse("users:logout"))
        self.assertRedirects(response, "/accounts/login/", fetch_redirect_response=False)

    def test_profile_edit_updates_account_and_profile_together(self):
        user = self.user
        self.client.force_login(user)

        response = self.client.post(
            reverse("users:profile_edit"),
            {
                "first_name": "Ari",
                "last_name": "Lee",
                "email": "ari.lee@example.com",
                "phone": "555-0101",
                "bio": "Saving for a rainy day.",
            },
        )

        self.assertRedirects(response, reverse("users:profile"))
        user.refresh_from_db()
        self.assertEqual(user.email, "ari.lee@example.com")
        self.assertEqual(user.profile.phone, "555-0101")
        self.assertEqual(user.profile.bio, "Saving for a rainy day.")

    def test_password_change_keeps_user_authenticated(self):
        self.client.force_login(self.user)

        response = self.client.post(
            reverse("users:password_change"),
            {
                "old_password": "GoodPass!901",
                "new_password1": "EvenBetterPass!932",
                "new_password2": "EvenBetterPass!932",
            },
        )

        self.assertRedirects(response, reverse("users:password_change_done"))
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password("EvenBetterPass!932"))
        self.assertEqual(int(self.client.session["_auth_user_id"]), self.user.pk)

    def test_profile_is_created_for_existing_users_when_opened(self):
        user = self.user
        self.client.force_login(user)

        response = self.client.get(reverse("users:profile"))

        self.assertEqual(response.status_code, 200)
        self.assertTrue(Profile.objects.filter(user=user).exists())


class PasswordRecoveryTests(TestCase):
    def test_password_reset_sends_email_for_registered_email(self):
        User.objects.create_user(
            username="arilee",
            email="ari@example.com",
            password="GoodPass!901",
        )

        response = self.client.post(
            reverse("users:password_reset"),
            {"email": "ari@example.com"},
        )

        self.assertRedirects(response, reverse("users:password_reset_done"))
        self.assertEqual(len(self.mail.outbox), 1)
        self.assertIn("password/reset/", self.mail.outbox[0].body)