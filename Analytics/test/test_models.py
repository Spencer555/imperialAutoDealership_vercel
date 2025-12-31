from django.contrib.auth import get_user_model
from Analytics.views import get_client_ip, ourAnalytics
from datetime import datetime, timedelta, date
from unittest.mock import MagicMock, patch
from django.http import HttpRequest
from django.test import RequestFactory, TestCase
from django.test import TestCase
from Analytics.models import Analytics
from django.utils import timezone

class AnalyticsModelTest(TestCase):

    def setUp(self):
        self.analytics = Analytics.objects.create(
            ipaddress="192.168.0.1",
            views=5,
            times_views=10,
            device_family="iPhone",
            browser_family="Safari",
            os_family="iOS",
            is_mobile=True,
            user="john"
        )

    def test_str_method(self):
        self.assertEqual(str(self.analytics), "192.168.0.1 - 10")

    def test_default_values(self):
        analytics = Analytics.objects.create(ipaddress="10.0.0.1")
        self.assertEqual(analytics.views, 0)
        self.assertEqual(analytics.times_views, 0)
        self.assertFalse(analytics.is_pc)
        self.assertIsNotNone(analytics.time_visited)
        self.assertIsNotNone(analytics.date_visited)

    def test_verbose_name_plural(self):
        self.assertEqual(str(Analytics._meta.verbose_name_plural), "Analytics")


User = get_user_model()


class TestGetClientIP(TestCase):
    def test_get_client_ip_from_x_forwarded_for(self):
        request = HttpRequest()
        request.META['HTTP_X_FORWARDED_FOR'] = '123.45.67.89, 111.222.333.444'
        ip = get_client_ip(request)
        self.assertEqual(ip, '123.45.67.89')

    def test_get_client_ip_from_remote_addr(self):
        request = HttpRequest()
        request.META['REMOTE_ADDR'] = '192.168.0.55'
        ip = get_client_ip(request)
        self.assertEqual(ip, '192.168.0.55')


class TestOurAnalytics(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='john', password='pass123', email='spl@gmail.com')
        self.factory = RequestFactory()

    @patch('Analytics.views.get_client_ip', return_value='8.8.8.8')
    def test_creates_new_analytics_entry(self, mock_ip):
        request = self.factory.get('/')
        request.user = self.user

        # mock user_agent attributes
        request.user_agent = MagicMock()
        request.user_agent.is_mobile = True
        request.user_agent.is_tablet = False
        request.user_agent.is_touch_capable = True
        request.user_agent.is_pc = False
        request.user_agent.is_bot = False
        request.user_agent.browser.family = "Chrome"
        request.user_agent.browser.version = "117.0"
        request.user_agent.browser.version_string = "117"
        request.user_agent.os.family = "Android"
        request.user_agent.os.version = "14"
        request.user_agent.os.version_string = "14"
        request.user_agent.device.family = "Samsung"
        request.user_agent.device.brand = "Samsung"
        request.user_agent.device.model = "Galaxy S24"

        response = ourAnalytics(request)
        self.assertEqual(response.status_code, 204)
        self.assertEqual(Analytics.objects.count(), 1)
        analytics = Analytics.objects.first()
        self.assertEqual(analytics.ipaddress, '8.8.8.8')
        self.assertTrue(analytics.is_mobile)
        self.assertEqual(analytics.browser_family, 'Chrome')

    def test_existing_ip_updates_times_views_after_1_hour(self):
        old_record = Analytics.objects.create(
            ipaddress='1.2.3.4',
            times_views=1,
            time_visited=timezone.now() - timedelta(hours=2),
            date_visited=date.today()
        )

        request = self.factory.get('/')
        request.user = self.user
        request.user_agent = MagicMock(
            is_mobile=False, is_tablet=False, is_touch_capable=False,
            is_pc=True, is_bot=False,
            browser=MagicMock(family='Firefox', version='118',
                              version_string='118'),
            os=MagicMock(family='Windows', version='11', version_string='11'),
            device=MagicMock(family='Dell', brand='Dell', model='XPS')
        )

        with patch('Analytics.views.get_client_ip', return_value='1.2.3.4'):
            response = ourAnalytics(request)

        old_record.refresh_from_db()
        self.assertEqual(old_record.times_views, 2)
        self.assertEqual(response.status_code, 204)
