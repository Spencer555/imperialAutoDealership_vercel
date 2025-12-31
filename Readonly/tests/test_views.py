from django.test import TestCase
from django.urls import reverse


class TestReadonlyViews(TestCase):
    """
    Unit tests for the Readonly app views:
    - TermsAndCondtions
    - Privacy
    """

    def test_terms_and_conditions_view_get(self):
        """
        Ensure the Terms and Conditions page renders correctly with the right template.
        """
        response = self.client.get(reverse("terms-and-conditions"))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "readonly/terms_and_condition.html")

    def test_privacy_view_get(self):
        """
        Ensure the Privacy page renders correctly with the right template.
        """
        response = self.client.get(reverse("privacy"))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "readonly/privacy.html")
