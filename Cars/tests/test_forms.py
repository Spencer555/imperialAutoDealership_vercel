from django.test import TestCase
from django.core.files.uploadedfile import SimpleUploadedFile
from Cars.forms import CarForm, CarImageForm, CarEnquiryForm
from Cars.models import Car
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


class CarsFormsTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="formuser", email="f@example.com", password="pass123")
        self.image = get_temporary_image()

        # create a Car instance to reference in forms
        self.car = Car.objects.create(
            main_image=self.image,
            description="desc",
            title="title",
            condition="New",
            makes_and_model="Toyota Corolla",
            mileage=10000,
            location="Accra",
            steering="Right",
            color="Blue",
            transmission="Automatic",
            fuel="Petrol",
            interior_color="Black",
            year_manufactured="2021",
            registered=False,
            price="10000.00",
            accessories="none",
            contact_no="+233201234567",
            region="GREATER ACCRA ",
            user=self.user
        )

    def test_car_form_valid(self):
        data = {
            "description": "desc2",
            "title": "New title",
            "condition": "Local Used",
            "makes_and_model": self.car.makes_and_model,
            "mileage": 5000,
            "location": "Kumasi",
            "steering": "Right",
            "color": "Red",
            "transmission": "Manual",
            "fuel": "Petrol",
            "interior_color": "Grey",
            "year_manufactured": "2019",
            "registered": False,
            "price": "8000.00",
            "accessories": "access",
            "contact_no": "+233501234567",
            "region": "GREATER ACCRA ",
            "user": self.user.id
        }
    # create a new in-memory image for this test
        new_image = get_temporary_image()
        form = CarForm(data=data, files={"main_image": new_image})
        self.assertTrue(form.is_valid(), form.errors.as_json())
   
    def test_car_form_invalid_year(self):
        # YearField expects 4-digit year; provide invalid year
        data = {
            "description": "desc2",
            "title": "New title",
            "condition": "Local Used",
            "makes_and_model": self.car.makes_and_model,
            "mileage": 5000,
            "location": "Kumasi",
            "steering": "Right",
            "color": "Red",
            "transmission": "Manual",
            "fuel": "Petrol",
            "interior_color": "Grey",
            "year_manufactured": "20a9",  # invalid
            "registered": False,
            "price": "8000.00",
            "accessories": "access",
            "contact_no": "+233501234567",
            "region": "GREATER ACCRA ",
            "user": self.user.id
        }
        new_image = get_temporary_image()
        form = CarForm(data=data, files={"main_image": new_image})
        self.assertFalse(form.is_valid())
        self.assertIn("year_manufactured", form.errors)

    def test_car_image_form_valid(self):
        new_image = get_temporary_image()
        data = {"user": self.user.id, "car": self.car.id}
        form = CarImageForm(data=data, files={"image": new_image})
        self.assertTrue(form.is_valid(), form.errors.as_json())

    def test_car_enquiry_form_valid(self):
        data = {
            "car": self.car.id,
            "name": "Bob",
            "contact_no": "+233501234567",
            "message": "Hi",
            "email": "bob@example.com"
        }
        form = CarEnquiryForm(data=data)
        self.assertTrue(form.is_valid(), form.errors.as_json())
