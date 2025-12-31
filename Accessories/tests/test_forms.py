from Accessories.forms import AccessoriesForm, AccessoriesImageForm
from unittest.mock import patch
from django.test import TestCase
from django.core.files.uploadedfile import SimpleUploadedFile
from django.contrib.auth import get_user_model
from Accessories.forms import AccessoriesForm, AccessoriesImageForm, AccessoriesEnquiryForm
from Accessories.models import Accessories
from io import BytesIO
from PIL import Image

User = get_user_model()


# ---------- Helper ----------
def get_temporary_image():
    image_io = BytesIO()
    image = Image.new("RGB", (100, 100), color=(255, 0, 0))
    image.save(image_io, format='JPEG')
    image_io.seek(0)
    return SimpleUploadedFile("test.jpg", image_io.read(), content_type="image/jpeg")


class AccessoriesFormTest(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username='formuser',
            password='pass123',
            email='spl@gmail.com'
        )
        self.image = get_temporary_image()

    # ✅ Correct placement of patch decorator
    @patch('django.core.files.images.get_image_dimensions', return_value=(100, 100))
    def test_valid_accessories_form(self, mock_get_image_dimensions):
        form_data = {
            'name': 'Charger',
            'description': 'Fast charging USB-C',
            'price': 29.99,
            'contact_no': '+233 555555555',
            'user': self.user.id,
        }
        form = AccessoriesForm(data=form_data, files={'main_image': self.image})
        self.assertTrue(form.is_valid())

    def test_invalid_accessories_form(self):
        form = AccessoriesForm(data={})
        self.assertFalse(form.is_valid())

    # ✅ Also patch here to bypass Pillow’s image validation
    @patch('django.core.files.images.get_image_dimensions', return_value=(100, 100))
    def test_valid_accessories_image_form(self, mock_get_image_dimensions):
        accessory = Accessories.objects.create(
            name='Phone Holder',
            description='Car phone holder',
            main_image=self.image,
            price=15.00,
            user=self.user
        )
        form = AccessoriesImageForm(
            data={'accessories': accessory.id, 'user': self.user.id},
            files={'image': self.image}
        )
        self.assertTrue(form.is_valid())



def create_test_image():
    """Generate a valid temporary image."""
    image = Image.new('RGB', (100, 100), color='blue')
    byte_io = BytesIO()
    image.save(byte_io, 'JPEG')
    byte_io.seek(0)
    return SimpleUploadedFile('test_image.jpg', byte_io.read(), content_type='image/jpeg')


class AccessoriesFormTest(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username='formuser', password='pass123', email='spl@gmail.com'
        )
        self.image = create_test_image()

    @patch('django.core.files.images.get_image_dimensions', return_value=(100, 100))
    def test_valid_accessories_form(self, mock_img_dim):
        form_data = {
            'name': 'Charger',
            'description': 'Fast charging USB-C',
            'price': 29.99,
            'contact_no': '+233 555555555',
            'user': self.user.id,
        }
        form = AccessoriesForm(data=form_data, files={
                               'main_image': self.image})
        self.assertTrue(form.is_valid())

    def test_invalid_accessories_form(self):
        form = AccessoriesForm(data={})
        self.assertFalse(form.is_valid())

    @patch('django.core.files.images.get_image_dimensions', return_value=(100, 100))
    def test_valid_accessories_image_form(self, mock_img_dim):
        accessory = Accessories.objects.create(
            name='Phone Holder',
            description='Car phone holder',
            main_image=self.image,
            price=15.00,
            user=self.user
        )

        image_file = create_test_image()  #   Create a new valid image here

        form = AccessoriesImageForm(
            data={'accessories': accessory.id, 'user': self.user.id},
            files={'image': image_file}
        )

        if not form.is_valid():  # debug if it still fails
            print(form.errors)
        self.assertTrue(form.is_valid())


  