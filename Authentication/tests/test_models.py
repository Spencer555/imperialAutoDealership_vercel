from django.test import TestCase
from Authentication.models import User




class UserModelTest(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="testuser",
            email="test@example.com",
            password="strongpassword123"
        )

    def test_user_creation_success(self):
        """Test a user is created successfully"""
        self.assertEqual(self.user.username, "testuser")
        self.assertEqual(self.user.email, "test@example.com")
        self.assertTrue(self.user.check_password("strongpassword123"))
        self.assertFalse(self.user.is_staff)
        self.assertTrue(self.user.is_active)
        self.assertFalse(self.user.is_superuser)

    def test_create_user_without_username_raises_error(self):
        """Ensure missing username raises an error"""
        with self.assertRaises(TypeError):
            User.objects.create_user(
                username=None, email="user@x.com", password="pass")

    def test_create_user_without_email_raises_error(self):
        """Ensure missing email raises an error"""
        with self.assertRaises(TypeError):
            User.objects.create_user(
                username="user", email=None, password="pass")

    def test_create_superuser_success(self):
        """Ensure a superuser is created properly"""
        superuser = User.objects.create_superuser(
            username="admin",
            email="admin@example.com",
            password="adminpass123"
        )
        self.assertTrue(superuser.is_staff)
        self.assertTrue(superuser.is_superuser)

    def test_create_superuser_without_password_raises_error(self):
        """Ensure missing password for superuser raises error"""
        with self.assertRaises(TypeError):
            User.objects.create_superuser(
                username="admin", email="admin@example.com", password=None)

    def test_str_representation(self):
        """Ensure __str__ returns formatted username and email"""
        self.assertEqual(str(self.user), "testuser - test@example.com")
