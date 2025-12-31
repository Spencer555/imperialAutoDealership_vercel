from django.test import SimpleTestCase
from django.urls import reverse, resolve
from Cars import views


class CarsUrlsTest(SimpleTestCase):
    def test_create_car_url(self):
        url = reverse("create-car")
        self.assertEqual(resolve(url).func.view_class, views.CreateCarView)

    def test_list_car_url(self):
        url = reverse("list-car")
        self.assertEqual(resolve(url).func.view_class, views.ListCarView)

    def test_detail_car_url(self):
        url = reverse("detail-car", args=["slug", 1])
        self.assertEqual(resolve(url).func.view_class, views.DetailCarView)

    def test_update_car_url(self):
        url = reverse("update-car", args=["slug", 1])
        self.assertEqual(resolve(url).func.view_class, views.UpdateCarView)

    def test_delete_car_url(self):
        url = reverse("delete-car", args=["slug", 1])
        self.assertEqual(resolve(url).func.view_class, views.DeleteCarView)

    def test_enquiry_list_urls(self):
        self.assertEqual(resolve(reverse("list-car-enquiry-attended-to")
                                 ).func.view_class, views.ListCarEnquiryAttendedTo)
        self.assertEqual(resolve(reverse("list-car-enquiry-not-attended-to")
                                 ).func.view_class, views.ListCarEnquiryNotAttendedTo)
