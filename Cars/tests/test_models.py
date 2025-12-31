from django.test import TestCase
from django.core.files.uploadedfile import SimpleUploadedFile
from Cars.models import Car, CarImage, CarEnquiry
from django.utils.text import slugify
from Authentication.models import User
from io import BytesIO
from PIL import Image


def get_temporary_image():
    """Create an in-memory test image."""
    temp_image = BytesIO()
    image = Image.new("RGB", (100, 100), color="red")
    image.save(temp_image, format="JPEG")
    temp_image.seek(0)
    return SimpleUploadedFile("test.jpg", temp_image.read(), content_type="image/jpeg")



class CarsModelsTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="modeluser", email="m@example.com", password="pass123")
        self.image = get_temporary_image()
        # Create a minimal Car
        self.car = Car.objects.create(
            main_image=self.image,
            description="Nice car",
            title="My Car",
            condition="New",
            makes_and_model="Toyota Corolla",
            mileage=12000,
            location="Accra",
            steering="Right",
            color="White",
            transmission="Automatic",
            fuel="Petrol",
            interior_color="Black",
            year_manufactured="2020",
            registered=False,
            price="15000.00",
            accessories="AC, FM",
            contact_no="+233 244000000",
            region="GREATER ACCRA ",
            user=self.user
        )

    def test_car_str(self):
        self.assertIn("Toyota Corolla", str(self.car))
        self.assertIn(str(self.car.price), str(self.car))

    def test_car_slug_auto_created(self):
        # slug should be created by save(); comparing to slugify(makes_and_model)
        self.assertEqual(self.car.slug, slugify(self.car.makes_and_model))

    def test_carimage_and_enquiry_str_and_slug(self):
        car_image = CarImage.objects.create(
            car=self.car, image=self.image, user=self.user)
        self.assertEqual(str(car_image), self.car.makes_and_model)
        self.assertEqual(car_image.slug, slugify(self.car.makes_and_model))

        enquiry = CarEnquiry.objects.create(
            car=self.car,
            name="Alice",
            contact_no="+233 201234567",
            message="Is this available?",
            email="a@example.com"
        )
        self.assertEqual(str(enquiry), self.car.makes_and_model)
        self.assertEqual(enquiry.slug, slugify(self.car.makes_and_model))
