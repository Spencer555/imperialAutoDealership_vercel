from django.test import SimpleTestCase
from django.urls import reverse, resolve
from Readonly import views


class TestReadonlyURLs(SimpleTestCase):
    """
    Unit tests for Readonly app URL configurations.
    Ensures each path resolves to the correct class-based view.
    """

    def test_terms_and_conditions_url_resolves(self):
        """Ensure 'terms-and-conditions/' resolves to TermsAndCondtions view."""
        url = reverse("terms-and-conditions")
        resolved_view = resolve(url).func.view_class
        self.assertEqual(resolved_view, views.TermsAndCondtions)

    def test_privacy_url_resolves(self):
        """Ensure 'privacy/' resolves to Privacy view."""
        url = reverse("privacy")
        resolved_view = resolve(url).func.view_class
        self.assertEqual(resolved_view, views.Privacy)
