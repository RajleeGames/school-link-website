"""Public website registration never writes student accounts or school records."""

import hashlib
import hmac
import io
from unittest.mock import patch

from django.test import TestCase, override_settings
from django.urls import reverse

from .onboarding import IntakeUnavailable, submit_school_application


class SchoolRegistrationWebsiteTests(TestCase):
    def setUp(self):
        self.path = reverse("register_school")
        self.payload = {
            "school_name": "Moshi Academy", "school_type": "primary", "school_mode": "day",
            "region": "Kilimanjaro", "district": "Moshi", "school_email": "school@moshi.example",
            "preferred_plan": "starter", "contact_name": "School Director", "applicant_role": "Headteacher",
            "contact_email": "owner@moshi.example", "contact_phone": "0712345678",
            "consent": "on",
        }

    def test_form_is_on_public_website_not_worldlink_and_requires_school_verification(self):
        registration = self.client.get(self.path)
        self.assertContains(registration, "Register your school")
        self.assertContains(registration, "WorldLink review")
        self.assertContains(registration, "Administrator login mobile number")
        self.assertContains(registration, "Phone number login, protected by SMS verification")
        self.assertNotContains(registration, 'name="requested_username"')
        self.assertNotContains(registration, "Preferred admin username")
        self.assertContains(self.client.get(reverse("home")), 'href="/register/"')
        self.assertEqual(self.client.get(reverse("registration_success")).status_code, 302)

    @patch("website.views.submit_school_application")
    def test_submission_only_uses_private_backend_and_shows_confirmation(self, submit):
        result = self.client.post(self.path, self.payload)
        self.assertRedirects(result, reverse("registration_success"))
        self.assertEqual(submit.call_count, 1)
        outgoing = submit.call_args[0][0]
        self.assertEqual(outgoing["school_name"], "Moshi Academy")
        self.assertEqual(outgoing["contact_phone"], "0712345678")
        self.assertRegex(outgoing["requested_username"], r"^sl_[0-9a-f]{24}$")
        self.assertNotIn("consent", outgoing)
        self.assertNotIn("website", outgoing)
        self.assertContains(self.client.get(reverse("registration_success")), "in review")
        # No duplicate application from the same browser session.
        self.assertEqual(self.client.post(self.path, self.payload).status_code, 200)
        self.assertEqual(submit.call_count, 1)

    @patch("website.views.submit_school_application")
    def test_user_cannot_choose_or_inject_internal_username(self, submit):
        result = self.client.post(self.path, {**self.payload, "requested_username": "someone_else"})
        self.assertRedirects(result, reverse("registration_success"))
        internal_username = submit.call_args[0][0]["requested_username"]
        self.assertNotEqual(internal_username, "someone_else")
        self.assertRegex(internal_username, r"^sl_[0-9a-f]{24}$")

    @patch("website.views.submit_school_application")
    def test_mobile_number_is_still_required(self, submit):
        response = self.client.post(self.path, {**self.payload, "contact_phone": ""})
        self.assertContains(response, "This field is required")
        self.assertEqual(submit.call_count, 0)

    @patch("website.views.submit_school_application")
    def test_invalid_or_unauthorised_application_is_never_sent(self, submit):
        result = self.client.post(self.path, {**self.payload, "contact_phone": "123"})
        self.assertContains(result, "valid Tanzania mobile number")
        self.assertEqual(submit.call_count, 0)
        result = self.client.post(self.path, {**self.payload, "website": "spam"})
        self.assertEqual(result.status_code, 200)
        self.assertEqual(submit.call_count, 0)

    @patch("website.views.submit_school_application", side_effect=IntakeUnavailable("Not connected"))
    def test_connection_failure_does_not_falsely_claim_success(self, submit):
        result = self.client.post(self.path, self.payload)
        self.assertContains(result, "could not securely submit")
        self.assertFalse(self.client.session.get("schoolink_registration_submitted_at"))

    @override_settings(
        DEBUG=True, SCHOOLINK_ACADEMY_INTAKE_URL="http://127.0.0.1:8000/integrations/website/applications/",
        SCHOOLINK_WEBSITE_INTAKE_SECRET="shared-test-secret",
    )
    @patch("website.onboarding.build_opener")
    def test_backend_sends_timestamped_hmac_not_a_browser_token(self, opener):
        response = io.BytesIO(b'{"ok":true}')
        response.status = 201
        opener.return_value.open.return_value = response
        submit_school_application({"school_name": "Moshi"})
        sent_request = opener.return_value.open.call_args.args[0]
        stamp = sent_request.headers["X-schoollink-timestamp"]
        signature = sent_request.headers["X-schoollink-signature"]
        expected = hmac.new(b"shared-test-secret", stamp.encode() + b"." + sent_request.data, hashlib.sha256).hexdigest()
        self.assertEqual(signature, expected)

    @override_settings(DEBUG=False, SCHOOLINK_ACADEMY_INTAKE_URL="http://example.org/integrations/website/applications/", SCHOOLINK_WEBSITE_INTAKE_SECRET="secret")
    def test_public_plain_http_backend_is_refused(self):
        with self.assertRaises(IntakeUnavailable):
            submit_school_application({"school_name": "Moshi"})
