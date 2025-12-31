from django.test import TestCase
from OurServices.forms import (
    ShipCarForUsSellForm,
    LetUsSellYourCarForm,
    ContactUsForEnquiresForm,
    CarRentalForm,
    CarRentalImageForm,
    RentCarForm,
    ListAccessoriesForm,
    ListCarRentalForm,
    ReqDrvSchForm,
    ListDrivingSchForm,
)
from django.core.files.uploadedfile import SimpleUploadedFile
from Authentication.models import User

from io import BytesIO
from PIL import Image
from django.test import TestCase
from OurServices.models import CarRental




# ---------- Helper ----------
def get_temporary_image():
    """Create an in-memory image for testing"""
    img = Image.new("RGB", (100, 100), color=(255, 0, 0))
    file = BytesIO()
    img.save(file, "JPEG")
    file.seek(0)
    return SimpleUploadedFile("test.jpg", file.read(), content_type="image/jpeg")




class TestOurServicesForms(TestCase):
    """Unit tests for all forms in OurServices app."""

    def setUp(self):
        # Create users
        self.user = User.objects.create_user(
            username="modeluser", email="m@example.com", password="pass123")
        self.user.save()
        
        self.car = CarRental.objects.create(car='Toyota Camry', description='this is my description', per='Per Hour', user=self.user, location='Accra', contact_no='+234 533425534', color="red", interior_color='cream', accessories='new accessories',rate=100, main_image=get_temporary_image(), region='VOLTA')
        self.car.save()

    def test_ship_car_for_us_sell_form_valid(self):
        form = ShipCarForUsSellForm(data={
            'your_name': 'John Doe',
            'email': 'john@example.com',
            'contact': '0501234567',
            'title': 'Toyota Camry',
            'contact_no': '0507654321',
            'makes_and_model': 'Mercedes Benz B-Class Hatchback',
            'country': "Afghanistan",
            'condition': 'New',
            'transmission': 'Automatic',
            'fuel': 'Petrol',
            'steering': 'Right',
            'year_manufactured': 2018,
            'price': 30000,
            'mileage': 45000,
            'color': 'Red',
            'interior_color': 'Black',
            'location': 'Accra',
            'accessories': 'Leather seats',
            'description': 'Good car',
            'anything_u_want_to_tell_us': 'Urgent sale'
        }, files={
            'main_image': get_temporary_image()
        })
        self.assertTrue(form.is_valid())

    def test_ship_car_for_us_sell_form_invalid(self):
        """Missing required fields should invalidate form."""
        form = ShipCarForUsSellForm(data={})
        self.assertFalse(form.is_valid())

    def test_let_us_sell_your_car_form_valid(self):
        form = LetUsSellYourCarForm(data={
            'your_name': 'Jane Doe',
            'email': 'jane@example.com',
            'contact': '0541234567',
            'title': 'Honda Civic',
            'contact_no': '0547654321',
            'makes_and_model': 'Mercedes Benz B-Class Hatchback',
            'condition': 'New',
            'transmission': 'Automatic',
            'fuel': 'Petrol',
            'region': 'VOLTA',
            'steering': 'Right',
            'year_manufactured': 2016,
            'price': 25000,
            'mileage': 50000,
            'color': 'Blue',
            'interior_color': 'Grey',
            'location': 'Kumasi',
            'accessories': 'Alloy wheels',
            'description': 'Perfect condition',
            'anything_u_want_to_tell_us': 'Quick sale',
        }, files={
            'main_image': get_temporary_image()
        })
        self.assertTrue(form.is_valid())

    def test_contact_us_for_enquires_form_valid(self):
        form = ContactUsForEnquiresForm(data={
            'name': 'Michael',
            'contact': '0240000000',
            'email': 'mike@example.com',
            'enquiry': 'Do you sell SUVs?',
        })
        self.assertTrue(form.is_valid())

    def test_contact_us_for_enquires_form_invalid(self):
        form = ContactUsForEnquiresForm(data={})
        self.assertFalse(form.is_valid())

    def test_car_rental_form_valid(self):
        form = CarRentalForm(data={
            'car': 'Toyota Corolla',
            'contact_no': '0508889999',
            'region': 'VOLTA',
            'per': 'Per Hour',
            'rate': 150,
            'color': 'White',
            'interior_color': 'Black',
            'location': 'Tema',
            'accessories': 'Air conditioning',
            'description': 'Clean car for rent',
            'user':self.user
        }, files={
            'main_image':get_temporary_image()
        })
        self.assertTrue(form.is_valid())


    def test_rent_car_form_valid(self):
        form = RentCarForm(data={
            'name': 'Samuel',
            'email': 'samuel@example.com',
            'contact': '0244000000',
            'location': 'Takoradi',
            'region': 'VOLTA',
            'car': self.car
        })
        self.assertTrue(form.is_valid())

    def test_list_accessories_form_valid(self):
        form = ListAccessoriesForm(data={
            'name': 'Kwame',
            'email': 'kwame@example.com',
            'contact_no': '0551231234',
            'price': 100,
            'description': 'Steering wheel cover',
            'region': 'VOLTA',
            
        }, files={
            'main_image': get_temporary_image()
        })
        self.assertTrue(form.is_valid())

    def test_list_car_rental_form_valid(self):
        form = ListCarRentalForm(data={
            'car': 'Nissan Versa',
            'email': 'renter@example.com',
            'contact_no': '0203334444',
            'region': 'VOLTA',
            'per': 'Per Hour',
            'rate': 250,
            'color': 'Silver',
            'interior_color': 'Beige',
            'location': 'Cape Coast',
            'accessories': 'Bluetooth audio',
            'description': 'Affordable rental'
            
        }, files={
            'main_image': get_temporary_image()
        })
        self.assertTrue(form.is_valid())

    def test_request_driving_school_form_valid(self):
        form = ReqDrvSchForm(data={
            'name': 'John',
            'location': 'Kumasi',
            'contact_no': '0245678901',
            'region': 'VOLTA',
            'email': 'john@example.com',
            'anything_else': 'Prefer weekends',
        })
        self.assertTrue(form.is_valid())

    def test_list_driving_school_form_valid(self):
        form = ListDrivingSchForm(data={
            'name': 'Manager',
            'driving_sch_name': 'Fast Learners Driving School',
            'location': 'Accra',
            'contact_no': '0271234567',
            'region': 'VOLTA',
            'email': 'info@fastlearners.com',
            'services_offered': 'Car training, License processing',
        })
        self.assertTrue(form.is_valid())

    def test_car_rental_image_form_valid(self):
        form = CarRentalImageForm(data={})
        self.assertFalse(form.is_valid())  # required fields missing
