from django.test import TestCase, Client
from django.urls import reverse
from django.core.files.uploadedfile import SimpleUploadedFile
from Authentication.models import User
from Accessories.models import Accessories
from django.core.files.uploadedfile import SimpleUploadedFile
from io import BytesIO
from PIL import Image


# ---------- Helper ----------
def get_temporary_image():
    """Create an in-memory image for testing"""
    img = Image.new("RGB", (100, 100), color=(255, 0, 0))
    file = BytesIO()
    img.save(file, "JPEG")
    file.seek(0)
    return SimpleUploadedFile("test.jpg", file.read(), content_type="image/jpeg")



class AccessoriesViewsTest(TestCase):

    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            username='staff', password='12345', email='spl@gmail.com')
        self.client.login(username='staff', password='12345')

        self.image = get_temporary_image()
        self.accessory = Accessories.objects.create(
            name="Phone Stand",
            description="Adjustable stand",
            main_image=self.image,
            price=10.00,
            contact_no="+233 555555555",
            user=self.user,
            slug="phone-stand"
        )

    def test_list_accessories_view(self):
        response = self.client.get(reverse('list-accessory'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'accessories/list_accessories.html')

    def test_create_accessory_view_post(self):
        response = self.client.post(reverse('create-accessory'), {
            'name': 'New Cable',
            'description': 'Fast USB-C cable',
            'price': 15.00,
            'contact_no': '+233 555555555',
            'user': self.user.id
        }, files={'main_image': self.image})
        self.assertEqual(response.status_code, 302)

    def test_update_accessory_view(self):
        response = self.client.post(reverse('update-accessory', args=[self.accessory.id, self.accessory.slug]), {
            'name': 'Updated Stand',
            'description': 'Updated description',
            'price': 20.00,
            'contact_no': '+233 555555555',
            'user': self.user.id
        }, files={'main_image': self.image})
        self.assertEqual(response.status_code, 302)

    def test_delete_accessory_view(self):
        response = self.client.post(
            reverse('delete-accessory', args=[self.accessory.id, self.accessory.slug]))
        self.assertEqual(response.status_code, 302)

    def test_detail_accessory_view(self):
        response = self.client.get(
            reverse('detail-accessory', args=[self.accessory.id, self.accessory.slug]))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(
            response, 'accessories/detail_accessories.html')
