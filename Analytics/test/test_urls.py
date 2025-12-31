from django.test import SimpleTestCase
from django.urls import reverse, resolve
from Analytics import views


class TestAnalyticsUrls(SimpleTestCase):
    def test_main_analytics_url_resolves(self):
        url = reverse('analytics')
        self.assertEqual(resolve(url).func.view_class, views.MainAnalytics)

    def test_search_analytics_url_resolves(self):
        url = reverse('search-analytics')
        self.assertEqual(resolve(url).func.view_class, views.AnalyticsSearch)
