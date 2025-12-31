from django.test import TestCase
from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.utils.text import slugify
from django.contrib.auth import get_user_model
from datetime import datetime
import os

from OurServices.models import (
    LetUsSellYourCar, ShipCarForUsSell, ContactUsForEnquires,
    CarRental, CarRentalImage, RentCar, ListCarRental,
    ListAccessories, RequestDrivingSch, ListDrivingSch,
    YearField, accessories_path, lists_accessories_images_path,
    list_rental_images_path, ship_path, ship_images_path,
    sell_path, sell_images_path, rental_path, rental_images_path
)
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




User = get_user_model()

class PathFunctionsTest(TestCase):
    def test_accessories_path_contains_correct_folder(self):
        filename = 'file.jpg'
        path = accessories_path(None, filename)
        self.assertIn('accessories', path)
        self.assertTrue(path.endswith(filename))

    def test_lists_accessories_images_path_contains_correct_folder(self):
        filename = 'img.png'
        path = lists_accessories_images_path(None, filename)
        self.assertIn('accessories_images', path)

    def test_list_rental_images_path_contains_correct_folder(self):
        path = list_rental_images_path(None, 'rental.jpg')
        self.assertIn('list_rental_images_path', path)

    def test_ship_path_and_ship_images_path(self):
        self.assertIn('ship_car', ship_path(None, 'ship.jpg'))
        self.assertIn('ship_car_images', ship_images_path(None, 'ship2.jpg'))

    def test_sell_path_and_sell_images_path(self):
        self.assertIn('sell_car', sell_path(None, 'sell.jpg'))
        self.assertIn('sell_car_images', sell_images_path(None, 'sell2.jpg'))

    def test_rental_path_and_rental_images_path(self):
        self.assertIn('rental_car', rental_path(None, 'rent.jpg'))
        self.assertIn('rental_car_images',rental_images_path(None, 'rent2.jpg'))


class YearFieldTest(TestCase):
    def test_valid_year(self):
        field = YearField()
        field.clean('2024', None)  # should not raise

    def test_invalid_year_raises_error(self):
        field = YearField()
        with self.assertRaises(ValidationError):
            field.clean('20A4', None)


class LetUsSellYourCarTest(TestCase):
    def setUp(self):
        self.image = get_temporary_image()
        self.instance = LetUsSellYourCar.objects.create(
            your_name="John Doe",
            main_image=self.image,
            description="Test description",
            title="Test car",
            condition="New",
            mileage=1000,
            location="Accra",
            steering="Left",
            color="Black",
            transmission="Automatic",
            fuel="Petrol",
            interior_color="Beige",
            year_manufactured="2020",
            accessories="All accessories",
            price=10000.50,
            anything_u_want_to_tell_us="Nothing",
            email="test@example.com",
            region="Greater Accra",
            makes_and_model="Toyota Corolla"
        )

    def test_slug_auto_created(self):
        self.assertEqual(self.instance.slug, slugify(self.instance.your_name))

    def test_str_method(self):
        self.assertIn("John Doe", str(self.instance))
        self.assertIn("Toyota Corolla", str(self.instance))


class ShipCarForUsSellTest(TestCase):
    def setUp(self):
        self.image = get_temporary_image()
        self.instance = ShipCarForUsSell.objects.create(
            your_name="Mary Jane",
            main_image=self.image,
            description="Shipping car",
            title="Ship Car",
            condition="Used",
            mileage=2000,
            location="Tema",
            steering="Right",
            color="Blue",
            transmission="Manual",
            country="Ghana",
            fuel="Diesel",
            interior_color="Gray",
            year_manufactured="2018",
            accessories="Basic",
            price=5000.00,
            anything_u_want_to_tell_us="Handle carefully",
            email="mary@example.com",
            makes_and_model="Honda Civic"
        )

    def test_slug_and_str(self):
        self.assertEqual(self.instance.slug, slugify(self.instance.your_name))
        self.assertIn("Mary Jane", str(self.instance))


class ContactUsForEnquiresTest(TestCase):
    def setUp(self):
        self.instance = ContactUsForEnquires.objects.create(
            name="Client",
            enquiry="Need more info",
            email="client@example.com"
        )

    def test_slug_and_str(self):
        self.assertEqual(self.instance.slug, slugify(self.instance.name))
        self.assertEqual(str(self.instance), "Client")


class CarRentalAndImageTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="modeluser", email="m@example.com", password="pass123")
        self.user.save()
        self.image = get_temporary_image()
        self.rental = CarRental.objects.create(
            car="Toyota Vitz",
            description="A small car",
            rate=100.00,
            per="Per Day",
            user=self.user,
            location="Accra",
            contact_no="+233 244567890",
            color="Red",
            interior_color="Black",
            accessories="Basic",
            main_image=self.image,
            region="VOLTA"
        )

    def test_car_rental_slug_and_str(self):
        self.assertEqual(self.rental.slug, slugify(self.rental.car))
        self.assertEqual(str(self.rental), "Toyota Vitz")

    def test_car_rental_image_str_and_slug(self):
        image = CarRentalImage.objects.create(
            image=self.image,
            car=self.rental,
            user=self.user
        )
        self.assertEqual(str(image), self.rental.car)
        self.assertEqual(image.slug, slugify(self.rental.car))


class RentCarTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="modeluser", email="m@example.com", password="pass123")
        self.user.save()
        self.image = get_temporary_image()
        self.rental = CarRental.objects.create(
            car="Kia Picanto",
            description="Compact car",
            rate=120.00,
            per="Per Dau",
            user=self.user,
            location="Accra",
            color="Silver",
            interior_color="Beige",
            accessories="Full",
            main_image=self.image,
            region="VOLTA"
        )
        self.instance = RentCar.objects.create(
            name="David",
            location="Accra",
            email="david@example.com",
            car=self.rental,
            region="VOLTA"
        )

    def test_slug_and_str(self):
        self.assertEqual(self.instance.slug, slugify(self.instance.name))
        self.assertEqual(str(self.instance), "David")


class ListModelsTest(TestCase):
    def setUp(self):
        self.image = get_temporary_image()

    def test_list_car_rental_model(self):
        instance = ListCarRental.objects.create(
            car="Range Rover",
            description="Luxury SUV",
            rate=200.00,
            per="Per Day",
            location="Accra",
            contact_no="+233 501234567",
            color="White",
            interior_color="Black",
            accessories="Full",
            main_image=self.image,
            email="info@example.com",
            region="VOLTA"
        )
        self.assertEqual(instance.slug, slugify(instance.car))
        self.assertEqual(str(instance), "Range Rover")


class ListAccessoriesModelTest(TestCase):
    def setUp(self):
        self.image = get_temporary_image()
        self.accessory = ListAccessories.objects.create(
            name="Car Charger",
            description="Fast charging car charger",
            main_image=self.image,
            price=120.00,
            contact_no="+233 501234567",
            region="VOLTA",
            email="shop@example.com",
        )

    def test_str_returns_name(self):
        """__str__() should return the accessory name."""
        self.assertEqual(str(self.accessory), "Car Charger")

    def test_slug_auto_generated(self):
        """Slug should be automatically created based on the name."""
        self.assertEqual(self.accessory.slug, slugify(self.accessory.name))

    def test_meta_verbose_name_plural(self):
        """Meta verbose_name_plural should be 'List Accessories'."""
        self.assertEqual(
            self.accessory._meta.verbose_name_plural,
            "List Accessories"
        )


class RequestDrivingSchModelTest(TestCase):
    def setUp(self):
        self.request = RequestDrivingSch.objects.create(
            name="John Doe",
            location="Kumasi",
            email="john@example.com",
            region="VOLTA",
            contact_no="+233 501234567",
            anything_else="I want weekend classes"
        )

    def test_str_returns_name_and_location(self):
        """__str__() should return '<name> - <location>'."""
        self.assertEqual(str(self.request), "John Doe - Kumasi")

    def test_slug_auto_generated(self):
        """Slug should be created from the name."""
        self.assertEqual(self.request.slug, slugify(self.request.name))

    def test_meta_verbose_name_plural(self):
        """Meta verbose_name_plural should be correct."""
        self.assertEqual(
            self.request._meta.verbose_name_plural,
            "request driving schs"
        )


class ListDrivingSchModelTest(TestCase):
    def setUp(self):
        self.listing = ListDrivingSch.objects.create(
            name="Bright",
            location="Accra",
            driving_sch_name="Bright Driving School",
            services_offered="Learner permit training",
            email="bright@example.com",
            region="VOLTA",
            contact_no="+233 501234567",
        )

    def test_str_returns_name_and_location(self):
        """__str__() should return '<name> - <location>'."""
        self.assertEqual(str(self.listing), "Bright - Accra")

    def test_slug_auto_generated(self):
        """Slug should be created automatically from the name."""
        self.assertEqual(self.listing.slug, slugify(self.listing.name))

    def test_meta_verbose_name_plural(self):
        """Meta verbose_name_plural should be 'list driving schs'."""
        self.assertEqual(
            self.listing._meta.verbose_name_plural,
            "list driving schs"
        )
