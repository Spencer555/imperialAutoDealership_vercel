from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth import get_user_model
from Analytics.models import Analytics



User = get_user_model()

class AnalyticsViewsTest(TestCase):
    

    def setUp(self):
            self.client = Client()

            # Create a staff/superuser
            self.user = User.objects.create_user(
                username='admin',
                email='admin@example.com',
                password='adminpass',
            )
            self.user.is_staff = True
            self.user.is_superuser=True
            self.user.is_active=True
            self.user.save()


            # Create a normal user
            self.normal_user = User.objects.create_user(
                username='normal',
                email='n@example.com',
                password='normalpass',
            )
            self.normal_user.is_staff=False
            self.normal_user.is_superuser=False
            self.normal_user.is_active=True
            self.normal_user.save()

            # Create analytics data
            self.analytics = Analytics.objects.create(
                ipaddress='192.168.1.1', times_views=5
            )

    def test_main_analytics_list_view(self):
        """Staff user should access analytics view successfully."""
        logged_in = self.client.login(email='admin@example.com', password='adminpass')
        self.assertTrue(logged_in)

        response = self.client.get(reverse('analytics'))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'analytics/analytics.html')
        self.assertIn('analytics', response.context)
        self.assertIn('total_visits', response.context)

    def test_non_staff_access_denied(self):
        """Non-staff user should receive 403 Forbidden."""
        logged_in = self.client.login(email='n@example.com', password='normalpass')
        self.assertTrue(logged_in, "Login failed for normal user — check AUTH_USER_MODEL username field")

        response = self.client.get(reverse('analytics'))
        self.assertEqual(response.status_code, 403)