from django.test import TestCase
from django.urls import reverse
from Cars.models import Car
from Accessories.models import Accessories
from OurServices.models import CarRental
from django.core.files.uploadedfile import SimpleUploadedFile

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


class CarSearchViewTest(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="testuser",
            email="test@example.com",
            password="strongpassword123"
        )

        self.car1 = Car.objects.create(
            main_image = get_temporary_image(),
            makes_and_model="Toyota Corolla",
            description="Reliable car",
            contact_no="12345",
            region="Accra",
            color="red",
            interior_color="black",
            accessories="radio",
            title="Corolla 2020",
            mileage="12000",
            steering="left",
            transmission="automatic",
            fuel="petrol",
            year_manufactured="2020",
            price="50000",
            user=self.user

        )

        self.car2 = Car.objects.create(
            main_image=get_temporary_image(),
            makes_and_model="Honda Civic",
            description="Sporty car",
            contact_no="67890",
            region="Kumasi",
            color="blue",
            interior_color="gray",
            accessories="camera",
            title="Civic 2021",
            mileage="9000",
            steering="right",
            transmission="manual",
            fuel="diesel",
            year_manufactured="2021",
            price="60000",
            user=self.user
        )

    def test_search_view_renders_correct_template(self):
        response = self.client.get(reverse("search-cars"))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "search/search_cars.html")

    def test_search_returns_matching_results(self):
        response = self.client.get(reverse("search-cars"), {"q": "Toyota"})
        self.assertContains(response, "Toyota Corolla")
        self.assertNotContains(response, "Honda Civic")

    def test_search_returns_multiple_results(self):
        response = self.client.get(reverse("search-cars"), {"q": "car"})
        self.assertContains(response, "Toyota Corolla")
        self.assertContains(response, "Honda Civic")

    def test_search_context_contains_count_and_query(self):
        response = self.client.get(reverse("search-cars"), {"q": "Toyota"})
        self.assertIn("count", response.context)
        self.assertIn("query", response.context)
        self.assertEqual(response.context["query"], "Toyota")
        self.assertEqual(response.context["count"], 1)


class AccessoriesSearchViewTest(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="testuser",
            email="test@example.com",
            password="strongpassword123"
        )

        self.accessory1 = Accessories.objects.create(
            name="Car Seat Cover",
            description="Leather seat cover",
            price="200",
            contact_no="0244000000",
            user= self.user,
            main_image = get_temporary_image()
        )
        self.accessory2 = Accessories.objects.create(
            name="Phone Holder",
            description="Dashboard phone holder",
            price="50",
            contact_no="0244111111",
            user= self.user,
            main_image = get_temporary_image()
        )

    def test_search_accessories_renders_correct_template(self):
        response = self.client.get(reverse("search-accessories"))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "search/search_accessories.html")

    def test_search_accessories_returns_matching_results(self):
        response = self.client.get(
            reverse("search-accessories"), {"q": "Seat"})
        self.assertContains(response, "Car Seat Cover")
        self.assertNotContains(response, "Phone Holder")

    def test_accessories_context_has_query_and_count(self):
        response = self.client.get(
            reverse("search-accessories"), {"q": "Seat"})
        self.assertIn("count", response.context)
        self.assertIn("query", response.context)
        self.assertEqual(response.context["count"], 1)
        self.assertEqual(response.context["query"], "Seat")


class RentalCarsSearchViewTest(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="testuser",
            email="test@example.com",
            password="strongpassword123"
        )


        self.rental1 = CarRental.objects.create(
            car="Toyota Camry",
            description="Luxury rental car",
            contact_no="0551234567",
            region="Accra",
            rate="400",
            per="day",
            color="black",
            interior_color="beige",
            accessories="AC, Bluetooth",
            user=self.user,
            main_image = get_temporary_image()
        )
        self.rental2 = CarRental.objects.create(
            car="Nissan Rogue",
            description="SUV rental",
            contact_no="0559876543",
            region="Kumasi",
            rate="500",
            per="day",
            color="white",
            interior_color="gray",
            accessories="GPS, Leather",
            user=self.user,
            main_image = get_temporary_image()
        )

    def test_rental_search_template_used(self):
        response = self.client.get(reverse("search-rentals"))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "search/search_car_rental.html")

    def test_rental_search_returns_matching_results(self):
        response = self.client.get(reverse("search-rentals"), {"q": "Toyota"})
        self.assertContains(response, "Toyota Camry")
        self.assertNotContains(response, "Nissan Rogue")

    def test_rental_search_context_data(self):
        response = self.client.get(reverse("search-rentals"), {"q": "Toyota"})
        self.assertEqual(response.context["query"], "Toyota")
        self.assertEqual(response.context["count"], 1)
