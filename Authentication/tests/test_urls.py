from django.test import SimpleTestCase
from django.urls import reverse, resolve
from Authentication.views import login
from django.contrib.auth.views import LogoutView


class TestUrls(SimpleTestCase):

    def test_login_url_resolves(self):
        url = reverse("login")
        self.assertEqual(resolve(url).func, login)

    def test_logout_url_resolves(self):
        url = reverse("logout")
        self.assertEqual(resolve(url).func.view_class, LogoutView)
