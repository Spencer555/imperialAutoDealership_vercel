from django.test import TestCase
from django.urls import reverse
from Authentication.models import User



class LoginViewTest(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="loginuser",
            email="login@example.com",
            password="password123"
        )
        self.login_url = reverse("login")

    def test_login_page_loads_correctly(self):
        """Ensure login page loads with GET"""
        response = self.client.get(self.login_url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "authentication/login.html")

    def test_login_with_valid_credentials(self):
        """Ensure login works with correct credentials"""
        response = self.client.post(self.login_url, {
            "email": "login@example.com",
            "password": "password123"
        })
        self.assertRedirects(response, reverse("list-car"))
        self.assertTrue("_auth_user_id" in self.client.session)

    def test_login_with_invalid_credentials(self):
        """Ensure invalid login credentials show warning"""
        response = self.client.post(self.login_url, {
            "email": "login@example.com",
            "password": "wrongpassword"
        }, follow=True)
        messages = list(response.context.get("messages"))
        self.assertEqual(str(messages[0]), "Invalid Credentials")
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "authentication/login.html")

    def test_login_with_blank_fields(self):
        """Ensure blank fields redirect with message"""
        response = self.client.post(self.login_url, {
            "email": "",
            "password": ""
        }, follow=True)
        messages = list(response.context.get("messages"))
        self.assertEqual(str(messages[0]), "Invalid Credentials")
        self.assertTemplateUsed(response, "authentication/login.html")
