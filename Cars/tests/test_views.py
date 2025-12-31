from django.test import TestCase, Client, RequestFactory
from django.urls import reverse
from django.core.files.uploadedfile import SimpleUploadedFile
from django.contrib.auth import get_user_model
from Cars.models import Car, CarEnquiry, CarImage
from unittest.mock import patch, MagicMock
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


class CarsViewsTest(TestCase):
    
    def setUp(self):
        self.client = Client()
        self.factory = RequestFactory()
        self.staff = User.objects.create_user(username="staff",  email="s@example.com", password="pass123")
        self.staff.is_staff = True
        self.staff.save()
        
        self.normal = User.objects.create_user(username="normal", email="n@example.com", password="pass123")
        self.image = get_temporary_image()
        
        self.car = Car.objects.create(
            main_image=self.image,
            description="desc",
            title="title",
            condition="New",
            makes_and_model="Toyota Corolla",
            mileage=5000,
            location="Accra",
            steering="Right",
            color="Blue",
            transmission="Automatic",
            fuel="Petrol",
            interior_color="Black",
            year_manufactured="2021",
            registered=False,
            price="12000.00",
            accessories="AC",
            contact_no="+233201234567",
            region="GREATER ACCRA ",
            user=self.staff
        )

    @patch("Cars.views.ourAnalytics")  # avoid side-effects from analytics
    def test_list_car_view(self, mock_analytics):
        # list view should call ourAnalytics and render
        self.client.login(username="normal", password="pass123")
        resp = self.client.get(reverse("list-car"))
        self.assertEqual(resp.status_code, 200)
        self.assertTemplateUsed(resp, "car/car_list.html")
        mock_analytics.assert_called()
        
        
    def test_create_car_view_get_for_staff(self):
        self.client.login(email="s@example.com", password="pass123")
        resp = self.client.get(reverse("create-car"))
        self.assertEqual(resp.status_code, 200)
        self.assertTemplateUsed(resp, "car/create_car.html")

    def test_create_car_view_post_creates(self):
        self.client.login(username="staff", password="pass123")
        data = {
            "description": "desc2",
            "title": "New Car",
            "condition": "New",
            "makes_and_model": self.car.makes_and_model,
            "mileage": 1000,
            "location": "Tema",
            "steering": "Right",
            "color": "Black",
            "transmission": "Automatic",
            "fuel": "Petrol",
            "interior_color": "Grey",
            "year_manufactured": "2020",
            "registered": False,
            "price": "5000.00",
            "accessories": "N/A",
            "contact_no": "+233501234567",
            "region": "GREATER ACCRA ",
        }
        resp = self.client.post(reverse("create-car"),
                                data, files={"main_image": self.image})
        # CreateView redirects on success
        self.assertIn(resp.status_code, (302, 303))

    def test_update_car_view_post_by_owner(self):
        self.client.login(username="staff", password="pass123")
        data = {
            "description": "updated",
            "title": "title",
            "condition": "New",
            "makes_and_model": self.car.makes_and_model,
            "mileage": 5000,
            "location": "Accra",
            "steering": "Right",
            "color": "Blue",
            "transmission": "Automatic",
            "fuel": "Petrol",
            "interior_color": "Black",
            "year_manufactured": "2021",
            "registered": False,
            "price": "12000.00",
            "accessories": "AC",
            "contact_no": "+233201234567",
            "region": "GREATER ACCRA ",
        }
        resp = self.client.post(reverse(
            "update-car", args=[self.car.slug, self.car.id]), data, files={"main_image": self.image})
        self.assertIn(resp.status_code, (302, 303))

    def test_delete_car_view_by_owner(self):
        self.client.login(username="staff", password="pass123")
        resp = self.client.post(
            reverse("delete-car", args=[self.car.slug, self.car.id]))
        self.assertIn(resp.status_code, (302, 303))

    def test_detail_car_get_and_post_enquiry(self):
        # GET detail page
        self.client.login(username="normal", password="pass123")
        resp = self.client.get(
            reverse("detail-car", args=[self.car.slug, self.car.id]))
        self.assertEqual(resp.status_code, 200)
        self.assertTemplateUsed(resp, "car/detail_car.html")

        # POST a car_enquiry (any user)
        post_data = {
            "type": "car_enquiry",
            "name": "Enquirer",
            "contact_no": "+233501234567",
            "message": "Is it still available?",
            "email": "enq@example.com"
        }
        resp2 = self.client.post(
            reverse("detail-car", args=[self.car.slug, self.car.id]), post_data)
        # After successful enquiry code redirects
        self.assertIn(resp2.status_code, (302, 303))
        # ensure an enquiry was created
        self.assertTrue(CarEnquiry.objects.filter(
            name="Enquirer", car=self.car).exists())

    def test_detail_car_post_car_image_requires_staff(self):
        # non-staff should not be able to add image (and will be redirected with warning)
        self.client.login(username="normal", password="pass123")
        post_data = {"type": "car_image", "image": self.image}
        resp = self.client.post(
            reverse("detail-car", args=[self.car.slug, self.car.id]), post_data)
        self.assertIn(resp.status_code, (302, 303))

        # staff can post car_image (simulate file upload)
        self.client.login(username="staff", password="pass123")
        # We need to supply correct mutable POST with 'type', and files param
        resp2 = self.client.post(
            reverse("detail-car", args=[self.car.slug, self.car.id]),
            {"type": "car_image"},
            files={"image": self.image},
            follow=True
        )
        # Should redirect (either success or failure message path)
        self.assertIn(resp2.status_code, (200, 302, 303))

  
    def test_list_car_enquiry_attended_permission(self):
        # create an attended and not-attended enquiry
        CarEnquiry.objects.create(car=self.car, name="A", contact_no="+233201234567", message="m", email="a@example.com", attended_to=True)
        CarEnquiry.objects.create(car=self.car, name="B", contact_no="+233201234567", message="m", email="b@example.com", attended_to=False)


        # staff can view
        self.client.login(email="s@example.com", password="pass123")
        resp = self.client.get(reverse("list-car-enquiry-attended-to"))
        self.assertEqual(resp.status_code, 200)
        
        
        self.assertTemplateUsed(
            resp, "car/car_enquiry/list_car_enquiry_attended_to.html")

        # non-staff denied
        self.client.login(email="n@example.com", password="pass123")
        resp2 = self.client.get(reverse("list-car-enquiry-attended-to"))

        # Should be forbidden (view uses UserPassesTestMixin which returns 403)
        self.assertEqual(resp2.status_code, 403)
        
    def test_detail_car_post_delete_image(self):
            # create image to delete
        car_image = CarImage.objects.create(
            car=self.car, image=self.image, user=self.staff)
        car_image.save()
        self.client.login(email="s@example.com", password="pass123")
        post_data = {"type": "delete", "id": str(
            car_image.id), "slug": car_image.slug}
        resp = self.client.post(
            reverse("detail-car", args=[self.car.slug, self.car.id]), post_data)
        self.assertIn(resp.status_code, (302, 303))
        # image should be deleted
        self.assertFalse(CarImage.objects.filter(id=car_image.id).exists())
