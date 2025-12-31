from django.test import TestCase
from django.core.files.uploadedfile import SimpleUploadedFile
from django.utils.text import slugify
from django.contrib.auth import get_user_model
from Accessories.models import Accessories, AccessoriesImages, AccessoriesEnquiry
from io import BytesIO
from PIL import Image

User = get_user_model()


# ---------- Helper ----------
def get_temporary_image():
    """Create an in-memory image for testing"""
    img = Image.new("RGB", (100, 100), color=(255, 0, 0))
    file = BytesIO()
    img.save(file, "JPEG")
    file.seek(0)
    return SimpleUploadedFile("test.jpg", file.read(), content_type="image/jpeg")




class AccessoriesModelTest(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser', password='password123', email='spl@gmail.com')
        self.image = get_temporary_image()
        self.accessory = Accessories.objects.create(
            name="Phone Case",
            description="Durable phone case",
            main_image=self.image,
            price=19.99,
            contact_no="+233 555555555",
            user=self.user
        )

    def test_str_method(self):
        self.assertEqual(str(self.accessory), "Phone Case")

    def test_slug_auto_created(self):
        self.assertEqual(self.accessory.slug, slugify(self.accessory.name))

    def test_accessory_image_creation(self):
        accessory_image = AccessoriesImages.objects.create(
            accessories=self.accessory,
            image=self.image,
            user=self.user
        )
        self.assertEqual(str(accessory_image), self.accessory.name)

    def test_enquiry_creation(self):
        enquiry = AccessoriesEnquiry.objects.create(
            accessory=self.accessory,
            name="John Doe",
            contact_no="+233 123456789",
            message="Is this available?",
            email="john@example.com"
        )
        self.assertEqual(str(enquiry), "John Doe")
        self.assertEqual(enquiry.slug, slugify(self.accessory.name))
