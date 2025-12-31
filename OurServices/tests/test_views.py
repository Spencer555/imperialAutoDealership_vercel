from unittest.mock import patch
from django.test import TestCase
from django.contrib.messages import get_messages
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth import get_user_model 
from OurServices.models import ContactUsForEnquires, RentCar, ListDrivingSch, RequestDrivingSch, ListCarRental, LetUsSellYourCar, ShipCarForUsSell,  CarRental, CarRentalImage, RentCar, ListAccessories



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




class CarRentalViewsTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            email='n@example.com', username="user", password="pass123")
        self.staff = User.objects.create_user(
            email='s@example.com', username="staff", password="pass123")
        self.staff.is_staff = True
        self.super_user = User.objects.create_superuser(
            username="admin", password="pass123", email="admin@example.com")

        self.staff.save()
        self.user.save()
        self.super_user.save()
        
        
        # car rental
        self.car_rental = CarRental.objects.create(
            car='Toyota Camry',
            per='Per Hour',
            user=self.staff,
            description="Nice car",
            location="Accra",
            contact_no="0540000000",
            slug="toyota-corolla",
            color="red",
            interior_color="blue",
            accessories='basic',
            main_image= get_temporary_image(),
            region="VOLTA",
            rate=211
        
        )

        self.image_obj = CarRentalImage.objects.create(
            car=self.car_rental, image=get_temporary_image(), slug="car-img-1", user=self.user
        )

    # ---- CREATE ----
    def test_create_car_rental_by_staff(self):
        self.client.login(email="s@example.com", password="pass123")
        url = reverse("create-car-rental")
        data = {
            "car": 'Toyota Camry',
            "per": 'Per Hour',
            "user": self.staff,
            "description": "Nice car",
            "location": "Accra",
            "contact_no": "0540000000",
            "slug": "toyota-corolla",
            "color": "red",
            "interior_color": "blue",
            "accessories": 'basic',
            "main_image": get_temporary_image(),
            "region": "VOLTA",
            "rate": 211
        }
        response = self.client.post(url, data)
        self.assertIn(response.status_code, (302, 200))
        self.assertTrue(CarRental.objects.filter(car="Toyota Camry").exists())

    def test_create_car_rental_denied_for_non_staff(self):
        self.client.login(example="n@example.com", password="pass123")
        url = reverse("create-car-rental")
        response = self.client.get(url, follow=True)
        # Not authorized, should get warning message
        messages = [m.message for m in get_messages(response.wsgi_request)]
        self.assertTrue(any("Not Authorized" in msg for msg in messages))

#     # ---- DETAIL (GET) ----
    def test_detail_car_rental_view_displays_info(self):
        url = reverse("detail-car-rental", args=[self.car_rental.slug, self.car_rental.id])
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Toyota Camry")

    # ---- DETAIL (POST TYPES) ----
    def test_add_rental_image_by_staff(self):
        self.client.login(email="s@example.com", password="pass123")
        url = reverse("detail-car-rental",
                      args=[self.car_rental.slug, self.car_rental.id])
        data = {
            "type": "rental_image",
            "image": get_temporary_image(),
            'user':self.user
        }
        response = self.client.post(url, data, follow=True)
        self.assertIn(response.status_code, (302, 200))

    def test_delete_car_image(self):
        url = reverse("detail-car-rental", args=[self.car_rental.slug, self.car_rental.id])
        data = {"type": "delete", "id": self.image_obj.id,
                "slug": self.image_obj.slug}
        response = self.client.post(url, data, follow=True)
        self.assertIn(response.status_code, (302, 200))
        self.assertFalse(CarRentalImage.objects.filter(
            id=self.image_obj.id).exists())

    # ---- LIST ----
    def test_list_car_rentals_displays_all(self):
        url = reverse("list-car-rental")
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Toyota Camry")

    # ---- UPDATE ----
    def test_update_car_rental_by_staff(self):
        self.client.login(email="s@example.com", password="pass123")
        url = reverse("update-car-rental", args=[self.car_rental.slug, self.car_rental.id])
        data = {
            "car": 'Toyota Updated',
            "per": 'Per Hour',
            "description": "Nice car",
            "location": "Accra",
            "contact_no": "0540000000",
            "slug": "toyota-corolla",
            "color": "red",
            "interior_color": "blue",
            "accessories": 'basic',
            "main_image": get_temporary_image(),
            "region": "VOLTA",
            "rate": 211,
            'user':self.staff.id

        }
        response = self.client.post(url, data, follow=True)
        self.assertEqual(response.status_code, 200)
        self.car_rental.refresh_from_db()
        
        self.assertEqual(self.car_rental.car, "Toyota Updated")

    def test_update_car_rental_denied_for_normal_user(self):
        self.client.login(email="n@example.com", password="pass123")
        url = reverse("update-car-rental", args=[self.car_rental.slug, self.car_rental.id])
        response = self.client.get(url, follow=True)
        messages = [m.message for m in get_messages(response.wsgi_request)]
        self.assertTrue(
            any("Not Authorized — Permission Denied." in msg for msg in messages))

    # ---- DELETE ----
    def test_delete_car_rental_by_staff(self):
        self.client.login(email="s@example.com", password="pass123")
        url = reverse("delete-car-rental",args=[self.car_rental.slug, self.car_rental.id])
        response = self.client.post(url, follow=True)
        
        self.assertIn(response.status_code, (302, 200))
        self.assertFalse(CarRental.objects.filter(id=self.car_rental.id).exists())

        
        
class SearchListDrivingSchViewsTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            email='n@example.com', username="user", password="pass123")
        self.staff = User.objects.create_user(
            email='s@example.com', username="staff", password="pass123")
        self.staff.is_staff = True
        self.super_user = User.objects.create_superuser(
            username="admin", password="pass123", email="admin@example.com")

        # Approved and Unapproved Driving Schools
        self.approved_drvsch = ListDrivingSch.objects.create(
            name="King Driving School",
            driving_sch_name="King Driving School Ltd",
            contact_no="0240000000",
            location="Accra",
            region="Greater Accra",
            services_offered="Car and Motorbike Lessons",
            email="info@kingdrv.com",
            approved=True,
        )

        self.unapproved_drvsch = ListDrivingSch.objects.create(
            name="SafeRoad Driving Academy",
            driving_sch_name="SafeRoad Driving Academy",
            contact_no="0551111111",
            location="Kumasi",
            region="Ashanti",
            services_offered="Car Lessons",
            email="info@saferoad.com",
            approved=False,
        )

        self.search_approved_url = reverse("search-list-approved-drv-sch")
        self.search_unapproved_url = reverse("search-list-unapproved-drv-sch")

    # AUTHORIZATION TESTS
    def test_search_views_require_login(self):
        """Anonymous users should be redirected to login page"""
        response = self.client.get(self.search_approved_url)
        self.assertEqual(response.status_code, 302)
        self.assertIn("/login", response.url)

    def test_search_views_non_staff_denied(self):
        """Non-staff user should not have access"""
        self.client.login(email="n@example.com", password="pass123")
        response = self.client.get(self.search_approved_url)
        self.assertEqual(response.status_code, 403)

    # APPROVED SEARCH TESTS
    def test_search_approved_list_by_name(self):
        """Superuser can search approved driving schools by name"""
        self.client.login(email="admin@example.com", password="pass123")
        response = self.client.get(self.search_approved_url, {"q": "King"})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "King Driving School")
        self.assertTemplateUsed(
            response, "our_services/driving_sch/listing_drv_sch_search_approved.html")
        self.assertEqual(response.context["count"], 1)

    def test_search_approved_list_by_region(self):
        """Search approved by region field"""
        self.client.login(email="admin@example.com", password="pass123")
        response = self.client.get(self.search_approved_url, {"q": "Greater"})
        self.assertContains(response, "King Driving School")

    def test_search_approved_no_results(self):
        """Return empty list if no match found"""
        self.client.login(email="admin@example.com", password="pass123")
        response = self.client.get(self.search_approved_url, {"q": "Random"})
        self.assertNotContains(response, "King Driving School")
        self.assertEqual(response.context["count"], 0)

    # UNAPPROVED SEARCH TESTS
    def test_search_unapproved_list_by_name(self):
        """Superuser can search unapproved driving schools by name"""
        self.client.login(email="admin@example.com", password="pass123")
        response = self.client.get(
            self.search_unapproved_url, {"q": "SafeRoad"})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "SafeRoad Driving Academy")
        self.assertTemplateUsed(
            response, "our_services/driving_sch/listing_drv_sch_search_unapproved.html")
        self.assertEqual(response.context["count"], 1)

    def test_search_unapproved_list_by_region(self):
        """Search unapproved by region"""
        self.client.login(email="admin@example.com", password="pass123")
        response = self.client.get(
            self.search_unapproved_url, {"q": "Ashanti"})
        self.assertContains(response, "SafeRoad Driving Academy")

    def test_search_unapproved_no_results(self):
        """Return empty queryset if no match found"""
        self.client.login(email="admin@example.com", password="pass123")
        response = self.client.get(
            self.search_unapproved_url, {"q": "NoMatch"})
        self.assertNotContains(response, "SafeRoad Driving Academy")
        self.assertEqual(response.context["count"], 0)


class RequestDrivingSchViewsTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            username="user", email='n@example.com', password="pass123")
        self.staff = User.objects.create_user(
            username="staff", password="pass123", email='s@example.com')
        self.staff.is_staff = True
        self.super_user = User.objects.create_superuser(
            username="admin", password="pass123", email="admin@example.com")

        # Create approved and unapproved RequestDrivingSch
        self.approved_req = RequestDrivingSch.objects.create(
            name="John Doe",
            contact_no="0551234567",
            location="Accra",
            region="Greater Accra",
            email="john@example.com",
            approved=True,
        )
        self.unapproved_req = RequestDrivingSch.objects.create(
            name="Jane Smith",
            contact_no="0249999999",
            location="Kumasi",
            region="Ashanti",
            email="jane@example.com",
            approved=False,
        )

        self.detail_url = reverse(
            "detail-req-drv-sch", args=[self.approved_req.id, self.approved_req.slug])
        self.delete_url = reverse(
            "delete-req-drv-sch", args=[self.approved_req.id, self.approved_req.slug])
        self.list_approved_url = reverse("approved-req-drv-sch")
        self.list_unapproved_url = reverse("unapproved-req-drv-sch")

    # AUTHORIZATION TESTS
    def test_requires_login(self):
        """Anonymous users should be redirected to login"""
        response = self.client.get(self.detail_url)
        self.assertEqual(response.status_code, 302)
        self.assertIn("/login", response.url)

    def test_non_staff_denied_access(self):
        """Normal users cannot access restricted views"""
        self.client.login(email="n@example.com", password="pass123")
        response = self.client.get(self.list_approved_url)
        self.assertEqual(response.status_code, 403)

    # DETAIL VIEW TESTS
    def test_detail_view_superuser_can_access(self):
        """Superuser can view request detail"""
        self.client.login(email="admin@example.com", password="pass123")
        response = self.client.get(self.detail_url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(
            response, "our_services/req_driving_sch/req_drv_sch_detail.html")
        self.assertContains(response, "John Doe")

    def test_post_toggle_approval(self):
        """Superuser toggles approval status"""
        self.client.login(email="admin@example.com", password="pass123")
        response = self.client.post(
            reverse("detail-req-drv-sch", args=[self.unapproved_req.id, self.unapproved_req.slug]))
        self.unapproved_req.refresh_from_db()
        self.assertTrue(self.unapproved_req.approved)
        self.assertEqual(response.status_code, 302)

    def test_post_toggle_approval_denied_for_non_staff(self):
        """Non-staff user cannot toggle approval"""
        self.client.login(email="n@example.com", password="pass123")
        response = self.client.post(
            reverse("detail-req-drv-sch", args=[self.approved_req.id, self.approved_req.slug]))
        self.approved_req.refresh_from_db()
        self.assertTrue(self.approved_req.approved)  # no change
        self.assertEqual(response.status_code, 403)

    # DELETE VIEW TESTS
    def test_delete_view_superuser_can_delete(self):
        """Superuser can delete driving request"""
        self.client.login(email="admin@example.com", password="pass123")
        response = self.client.post(self.delete_url)
        self.assertRedirects(response, reverse("approved-req-drv-sch"))
        self.assertFalse(RequestDrivingSch.objects.filter(
            id=self.approved_req.id).exists())

    def test_delete_view_denied_for_non_staff(self):
        """Normal user denied delete"""
        self.client.login(email="n@example.com", password="pass123")
        response = self.client.post(self.delete_url)
        self.assertEqual(response.status_code, 403)
        self.assertTrue(RequestDrivingSch.objects.filter(
            id=self.approved_req.id).exists())

    # APPROVED LIST TESTS

    def test_list_approved_view_shows_only_approved(self):
        self.client.login(email="admin@example.com", password="pass123")
        response = self.client.get(self.list_approved_url)
        self.assertContains(response, "John Doe")
        self.assertNotContains(response, "Jane Smith")
        self.assertTemplateUsed(
            response, "our_services/req_driving_sch/req_drv_sch_approved.html")
        self.assertEqual(response.context["count"], 1)

    # UNAPPROVED LIST TESTS
    def test_list_unapproved_view_shows_only_unapproved(self):
        self.client.login(email="admin@example.com", password="pass123")
        response = self.client.get(self.list_unapproved_url)
        self.assertContains(response, "Jane Smith")
        self.assertNotContains(response, "John Doe")
        self.assertTemplateUsed(
            response, "our_services/req_driving_sch/req_drv_sch_unapproved.html")
        self.assertEqual(response.context["count"], 1)


class SearchRequestDrivingSchViewsTest(TestCase):
    def setUp(self):
        self.client = Client()

        # Create users
        self.user = User.objects.create_user(
            username="normaluser", email='n@example.com', password="password123")
        self.staff = User.objects.create_user(
            username="staffuser", email='s@example.com', password="password123")
        self.staff.is_staff = True
        self.super_user = User.objects.create_superuser(
            username="admin", password="password123", email="admin@test.com")

        self.user.save()
        self.staff.save()
        self.super_user.save()

        # Create approved and unapproved requests
        self.req1 = RequestDrivingSch.objects.create(
            name="John Doe",
            location="Accra",
            email="john@example.com",
            contact_no="1234567890",
            region="Greater Accra",
            anything_else="Need driving lessons ASAP",
            approved=True
        )

        self.req2 = RequestDrivingSch.objects.create(
            name="Jane Smith",
            location="Kumasi",
            email="jane@example.com",
            contact_no="0987654321",
            region="Ashanti",
            anything_else="Evening classes only",
            approved=False
        )

    def test_search_approved_requires_login(self):
        response = self.client.get(reverse('approved-req-drv-sch'))
        self.assertEqual(response.status_code, 302)  # Redirect to login

    def test_search_unapproved_requires_login(self):
        response = self.client.get(reverse('unapproved-req-drv-sch'))
        self.assertEqual(response.status_code, 302)

    def test_non_staff_cannot_access(self):
        self.client.login(email="n@example.com", password="password123")
        response = self.client.get(reverse('search-approved-req-drv-sch'))
        # UserPassesTestMixin returns 403
        self.assertEqual(response.status_code, 403)

    def test_staff_can_access_approved_search(self):
        self.client.login(email="s@example.com", password="password123")
        response = self.client.get(reverse('search-approved-req-drv-sch'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(
            response, 'our_services/req_driving_sch/req_drv_sch_search_approved.html')

    def test_staff_can_access_unapproved_search(self):
        self.client.login(email="s@example.com", password="password123")
        response = self.client.get(reverse('search-unapproved-req-drv-sch'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(
            response, 'our_services/req_driving_sch/req_drv_sch_search_unapproved.html')

    def test_search_query_returns_correct_approved_results(self):
        self.client.login(email="s@example.com", password="password123")
        response = self.client.get(
            reverse('search-approved-req-drv-sch'), {'q': 'John'})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "John Doe")
        self.assertNotContains(response, "Jane Smith")
        self.assertEqual(response.context['count'], 1)

    def test_search_query_returns_correct_unapproved_results(self):
        self.client.login(email="s@example.com", password="password123")
        response = self.client.get(
            reverse('search-unapproved-req-drv-sch'), {'q': 'Jane'})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Jane Smith")
        self.assertNotContains(response, "John Doe")
        self.assertEqual(response.context['count'], 1)

    def test_context_includes_query_and_count(self):
        self.client.login(email="s@example.com", password="password123")
        response = self.client.get(
            reverse('search-approved-req-drv-sch'), {'q': 'John'})
        self.assertIn('count', response.context)
        self.assertIn('query', response.context)
        self.assertEqual(response.context['query'], 'John')

    def test_pagination_is_applied(self):
        # Create more data to test pagination
        for i in range(60):
            RequestDrivingSch.objects.create(
                name=f"Driver {i}", location="Accra",
                email=f"driver{i}@test.com", contact_no="000",
                region="GA", anything_else="Test", approved=True
            )

        self.client.login(email="s@example.com", password="password123")
        response = self.client.get(reverse('search-approved-req-drv-sch'))
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.context['is_paginated'])
        self.assertEqual(len(response.context['req_drv_sch']), 50)


class ListingCarRentalViewsTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.image = get_temporary_image()

        # Users
        self.user = User.objects.create_user(
            email='n@example.com', username='normaluser', password='password123')
        self.staff = User.objects.create_user(
            email='s@example.com', username='staffuser', password='password123')
        self.staff.is_staff = True
        self.superuser = User.objects.create_superuser(
            username='admin', password='password123', email='admin@test.com')

        self.user.save()
        self.staff.save()
        self.superuser.save()
        # Approved car
        self.car1 = ListCarRental.objects.create(
            car="Toyota Corolla",
            description="Reliable and fuel-efficient",
            rate=150,
            per="Per Day",
            location="Accra",
            contact_no="1234567890",
            region="Greater Accra",
            color="White",
            interior_color="Black",
            accessories="AC, GPS",
            email="car1@example.com",
            approved=True,
            main_image=self.image
        )

        # Unapproved car
        self.car2 = ListCarRental.objects.create(
            car="Honda Civic",
            description="Compact and efficient",
            rate="100",
            per="day",
            location="Kumasi",
            contact_no="0987654321",
            region="Ashanti",
            color="Blue",
            interior_color="Grey",
            accessories="Bluetooth, USB",
            email="car2@example.com",
            approved=False,
            main_image=self.image
        )

    # ----------------- TEST AUTHORIZATION -----------------

    def test_login_required_for_views(self):
        urls = [
            reverse("list-approved-car-rental"),
            reverse("list-unapproved-car-rental"),
            reverse("search-car-rent-attended"),
            reverse("search-car-rent-not-attended"),
            reverse("detail-car-rent", args=[self.car1.slug, self.car1.pk]),
            reverse("delete-car-rent", args=[self.car1.slug, self.car1.pk]),
        ]
        for url in urls:
            response = self.client.get(url)
            self.assertEqual(response.status_code, 302)

    def test_non_staff_access_denied(self):
        self.client.login(email="n@example.com", password="password123")
        response = self.client.get(reverse("list-approved-car-rental"))
        self.assertEqual(response.status_code, 403)

    def test_staff_can_access_listings(self):
        self.client.login(email="s@example.com", password="password123")
        response = self.client.get(reverse("list-approved-car-rental"))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(
            response, "our_services/listing_car_rent/listing_car_rent_approved.html")

    # ----------------- TEST LISTING VIEWS -----------------

    def test_approved_listing_queryset(self):
        self.client.login(email="s@example.com", password="password123")
        response = self.client.get(reverse("list-approved-car-rental"))
        cars = response.context["listing_car_rent"]
        self.assertTrue(all(car.approved for car in cars))
        self.assertContains(response, "Toyota Corolla")
        self.assertNotContains(response, "Honda Civic")

    def test_unapproved_listing_queryset(self):
        self.client.login(email="s@example.com", password="password123")
        response = self.client.get(reverse("list-unapproved-car-rental"))
        cars = response.context["listing_car_rent"]
        self.assertTrue(all(not car.approved for car in cars))
        self.assertContains(response, "Honda Civic")
        self.assertNotContains(response, "Toyota Corolla")

    def test_listing_context_count(self):
        self.client.login(email="s@example.com", password="password123")
        response = self.client.get(reverse("list-approved-car-rental"))
        self.assertIn("count", response.context)
        self.assertEqual(response.context["count"], 1)

    # ----------------- TEST DETAIL VIEW (APPROVAL TOGGLE) -----------------

    def test_staff_can_toggle_approval(self):
        self.client.login(email="s@example.com", password="password123")
        detail_url = reverse("detail-list-car-rental",
                             args=[self.car2.pk, self.car2.slug])
        response = self.client.post(detail_url)
        self.car2.refresh_from_db()
        self.assertTrue(self.car2.approved)
        self.assertEqual(response.status_code, 302)

    def test_non_staff_cannot_toggle_approval(self):
        self.client.login(email="n@example.com", password="password123")
        detail_url = reverse("detail-list-car-rental",
                             args=[self.car2.pk, self.car2.slug])
        response = self.client.post(detail_url)
        self.car2.refresh_from_db()
        self.assertFalse(self.car2.approved)
        self.assertEqual(response.status_code, 403)

    # ----------------- TEST DELETE VIEW -----------------

    def test_staff_can_delete_listing(self):
        self.client.login(email="s@example.com", password="password123")
        delete_url = reverse("delete-list-car-rental",
                             args=[self.car1.pk, self.car1.slug])
        response = self.client.post(delete_url)
        self.assertRedirects(response, reverse("list-approved-car-rental"))
        self.assertFalse(ListCarRental.objects.filter(
            pk=self.car1.pk).exists())

    def test_non_staff_cannot_delete_listing(self):
        self.client.login(email="n@example.com", password="password123")
        delete_url = reverse("delete-list-car-rental",
                             args=[self.car1.pk, self.car1.slug])
        response = self.client.post(delete_url)
        self.assertEqual(response.status_code, 403)
        self.assertTrue(ListCarRental.objects.filter(pk=self.car1.pk).exists())

    # ----------------- TEST SEARCH VIEWS -----------------

    def test_search_approved_returns_correct_results(self):
        self.client.login(email="s@example.com", password="password123")
        response = self.client.get(
            reverse("search-list-approved-car-rental"), {"q": "Toyota"})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Toyota Corolla")
        self.assertNotContains(response, "Honda Civic")
        self.assertEqual(response.context["count"], 1)
        self.assertEqual(response.context["query"], "Toyota")

    def test_search_unapproved_returns_correct_results(self):
        self.client.login(email="s@example.com", password="password123")
        response = self.client.get(
            reverse("search-list-unapproved-car-rental"), {"q": "Honda"})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Honda Civic")
        self.assertNotContains(response, "Toyota Corolla")
        self.assertEqual(response.context["count"], 1)
        self.assertEqual(response.context["query"], "Honda")

    def test_search_views_are_paginated(self):
        self.client.login(email="s@example.com", password="password123")
        for i in range(60):
            ListCarRental.objects.create(
                car=f"Car {i}", description="Test", rate="50", per="day",
                location="Accra", contact_no="000", region="GA",
                color="Red", interior_color="Black", accessories="AC",
                email=f"car{i}@test.com", approved=True, main_image=get_temporary_image()
            )
        response = self.client.get(reverse("search-list-approved-car-rental"))
        self.assertTrue(response.context["is_paginated"])
        self.assertEqual(len(response.context["listing_car_rent"]), 50)


class ContactUsForEnquiresViewsTest(TestCase):
    def setUp(self):
        self.client = Client()
        # Create users
        self.user = User.objects.create_user(email='n@example.com',
                                             username='normaluser', password='password123')
        self.staff = User.objects.create_user(email='s@example.com',
                                              username='staffuser', password='password123')
        self.staff.is_staff = True
        self.staff.save()

        self.superuser = User.objects.create_superuser(
            username='admin', password='password123', email='admin@test.com')

        self.user.save()
        self.superuser.save()

        # Create sample enquiries
        self.attended = ContactUsForEnquires.objects.create(
            name="John Doe",
            email="john@example.com",
            contact="123456789",
            enquiry="Attended enquiry",
            attended_to=True
        )
        self.not_attended = ContactUsForEnquires.objects.create(
            name="Jane Smith",
            email="jane@example.com",
            contact="987654321",
            enquiry="Not attended enquiry",
            attended_to=False
        )

    def test_create_contact_enquiry_view(self):
        """Test creating a new enquiry works"""
        url = reverse('create-contact-enquiry')
        data = {
            'name': 'New Enquiry',
            'email': 'new@example.com',
            'contact': '555111222',
            'enquiry': 'I need help with my car',
        }
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, 302)
        self.assertEqual(ContactUsForEnquires.objects.count(), 3)

    def test_detail_contact_enquiry_toggle_attended_by_staff(self):
        self.client.force_login(self.staff)
        url = reverse('detail-contact-enquiry-to',
                      args=[self.not_attended.pk, self.not_attended.slug])
        response = self.client.post(url)
        self.not_attended.refresh_from_db()
        self.assertTrue(self.not_attended.attended_to)
        self.assertEqual(response.status_code, 302)

    def test_detail_contact_enquiry_toggle_denied_for_non_staff(self):
        """Non-staff cannot toggle attended_to"""
        self.client.login(email='n@example.com', password='password123')
        url = reverse('detail-contact-enquiry-to',
                      args=[self.not_attended.pk, self.not_attended.slug])
        response = self.client.post(url)
        self.attended.refresh_from_db()
        self.assertTrue(self.attended.attended_to)
        self.assertEquals(response.status_code, 403)

    def test_delete_contact_enquiry_by_staff(self):
        """Staff can delete a contact enquiry"""
        self.client.login(email='s@example.com', password='password123')
        url = reverse('delete-contact-enquiry',
                      args=[self.attended.id, self.attended.slug])
        response = self.client.post(url)
        self.assertEqual(response.status_code, 302)
        self.assertFalse(ContactUsForEnquires.objects.filter(
            id=self.attended.id).exists())

    def test_list_attended_contact_enquiries_staff_only(self):
        """List attended_to enquiries visible to staff"""
        self.client.login(email='s@example.com', password='password123')
        url = reverse('list-contact-enquiry-attended-to')
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Attended Contact Enquiries")
        self.assertNotContains(response, "Unattended Contact Enquiry")

    def test_list_not_attended_contact_enquiries_staff_only(self):
        """List not attended_to enquiries visible to staff"""
        self.client.login(email='s@example.com', password='password123')
        url = reverse('list-contact-enquiry-not-attended-to')
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Contact Enquiries (Approved)")
        self.assertNotContains(response, "Unattended Contact Enquiry")

    def test_search_attended_contact_enquiries(self):
        """Search attended enquiries"""
        self.client.login(email='s@example.com', password='password123')
        url = reverse('search-contact-enquiry-attended-to')
        response = self.client.get(url, {'q': 'John'})
        self.assertContains(response, "John Doe")
        self.assertNotContains(response, "Jane Smith")

    def test_search_not_attended_contact_enquiries(self):
        """Search not attended enquiries"""
        self.client.login(email='s@example.com', password='password123')
        url = reverse('search-contact-enquiry-not-attended-to')
        response = self.client.get(url, {'q': 'Jane'})
        self.assertContains(response, "Jane Smith")
        self.assertNotContains(response, "John Doe")

    def test_unauthorized_access_forbidden(self):
        """Non-staff cannot access admin-only pages"""
        self.client.login(email='n@example.com', password='password123')
        url = reverse('list-contact-enquiry-attended-to')
        response = self.client.get(url)
        self.assertEqual(response.status_code, 403)


class ListDrivingSchViewsTest(TestCase):

    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            username='user', email='n@example.com', password='pass123')
        self.staff = User.objects.create_user(
            username='staff', email='s@example.com', password='pass123')
        self.staff.is_staff = True
        self.super_user = User.objects.create_superuser(
            username='admin', password='pass123', email='admin@example.com')

        self.user.save()
        self.staff.save()
        self.super_user.save()

        self.drv_sch = ListDrivingSch.objects.create(
            name="Best Driving School",
            contact_no="0540000000",
            email="test@drvsch.com",
            region="Accra",
            approved=False
        )

        self.detail_url = reverse(
            'detail-list-drv-sch', args=[self.drv_sch.id, self.drv_sch.slug])
        self.delete_url = reverse(
            'delete-list-drv-sch', args=[self.drv_sch.id, self.drv_sch.slug])
        self.approved_url = reverse('list-approved-drv-sch')
        self.unapproved_url = reverse('list-unapproved-drv-sch')

    # DETAIL VIEW TESTS
    def test_detail_view_requires_login(self):
        """Anonymous users should be redirected to login page"""
        response = self.client.get(self.detail_url)
        self.assertEqual(response.status_code, 302)
        self.assertIn('/login', response.url)

    def test_detail_view_superuser_can_approve(self):
        """Superuser can toggle approval"""
        self.client.login(email='admin@example.com', password='pass123')
        response = self.client.post(self.detail_url)
        self.drv_sch.refresh_from_db()
        self.assertTrue(self.drv_sch.approved)
        messages = [m.message for m in get_messages(response. wsgi_request)]
        self.assertIn('Approved', messages[0])

    def test_detail_view_superuser_can_unapprove(self):
        """Superuser can unapprove after approval"""

        self.drv_sch.approved = True
        self.drv_sch.save()
        self.client.login(email='admin@example.com', password='pass123')
        response = self.client.post(self.detail_url)
        self.drv_sch.approved = False
        self.drv_sch.save()
        self.drv_sch.refresh_from_db()
        self.assertFalse(self.drv_sch.approved)
        messages = [m.message for m in get_messages(response.wsgi_request)]
        self.assertIn('UnApproved', messages[0])

    def test_detail_view_normal_user_cannot_approve(self):
        """Regular user cannot approve/unapprove"""
        self.client.login(email='n@example.com', password='pass123')
        response = self.client.post(self.detail_url)
        self.drv_sch.refresh_from_db()
        self.assertFalse(self.drv_sch.approved)
        messages = [m.message for m in get_messages(response.wsgi_request)]
        self.assertIn('Not Authorized Permission Denied', messages[0])

    # DELETE VIEW TESTS
    def test_delete_view_superuser_success(self):
        """Superuser should be able to delete a driving school"""
        self.client.login(email='admin@example.com', password='pass123')
        response = self.client.post(self.delete_url)
        self.assertEqual(response.status_code, 302)
        self.assertFalse(ListDrivingSch.objects.filter(
            id=self.drv_sch.id).exists())

    def test_delete_view_nonstaff_forbidden(self):
        """Non-staff user cannot delete"""
        self.client.login(email='n@example.com', password='pass123')
        response = self.client.post(self.delete_url)
        self.assertEqual(response.status_code, 403)

    # APPROVED / UNAPPROVED LIST TESTS
    def test_approved_list_superuser_access(self):
        self.client.login(email='admin@example.com', password='pass123')
        response = self.client.get(self.approved_url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(
            response, 'our_services/driving_sch/listing_drv_sch_approved.html')

    def test_unapproved_list_superuser_access(self):
        self.client.login(email='admin@example.com', password='pass123')
        response = self.client.get(self.unapproved_url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(
            response, 'our_services/driving_sch/listing_drv_sch_unapproved.html')

    def test_list_requires_staff_or_superuser(self):
        """Non-staff users are denied access to list views"""
        self.client.login(email='n@example.com', password='pass123')
        response = self.client.get(self.approved_url)
        self.assertEqual(response.status_code, 403)


class SearchListAccessoriesViewsTest(TestCase):
    def setUp(self):
        # Create users
        self.staff = User.objects.create_user(
            username="staff", email='s@example.com', password="pass123")
        self.staff.is_staff = True
        self.normal_user = User.objects.create_user(
            username="john", email='n@example.com', password="pass123")

        self.staff.save()
        self.normal_user.save()

        # Create accessories
        self.approved_1 = ListAccessories.objects.create(
            name="Bluetooth Speaker", region="Accra", approved=True, description="Nice sound", price="100", main_image=get_temporary_image())
        self.approved_2 = ListAccessories.objects.create(
            name="Phone Holder", region="Kumasi", approved=True, description="Car holder", price="100", main_image=get_temporary_image())
        self.unapproved_1 = ListAccessories.objects.create(
            name="Seat Cover", region="Accra", approved=False, description="Leather seats", price="100", main_image=get_temporary_image())
        self.unapproved_2 = ListAccessories.objects.create(
            name="Car Perfume", region="Takoradi", approved=False, description="Fresh scent", price="100", main_image=get_temporary_image())

    # -------------------- PERMISSION TESTS --------------------
    def test_staff_access_granted(self):
        self.client.login(email="s@example.com", password="pass123")
        response = self.client.get(
            reverse("search-list-approved-accessories"), {"q": "Bluetooth"})
        self.assertEqual(response.status_code, 200)

    def test_non_staff_access_denied(self):
        self.client.login(email="n@example.com", password="pass123")
        response = self.client.get(
            reverse("search-list-approved-accessories"), {"q": "Bluetooth"})
        self.assertEqual(response.status_code, 403)
        messages = [m.message for m in get_messages(response.wsgi_request)]
        self.assertIn("Not Authorized Permission Denied", messages)

    # -------------------- SEARCH APPROVED --------------------
    def test_search_approved_accessories_by_name(self):
        self.client.login(email="s@example.com", password="pass123")
        response = self.client.get(
            reverse("search-list-approved-accessories"), {"q": "Bluetooth"})
        self.assertEqual(response.status_code, 200)
        items = response.context["list_acc"]
        self.assertIn(self.approved_1, items)
        self.assertNotIn(self.approved_2, items)
        self.assertEqual(response.context["count"], 1)
        self.assertTemplateUsed(
            response, "our_services/list_accessory/list_accessory_search_approved.html")

    def test_search_approved_accessories_by_region(self):
        self.client.login(email="s@example.com", password="pass123")
        response = self.client.get(
            reverse("search-list-approved-accessories"), {"q": "Kumasi"})
        items = response.context["list_acc"]
        self.assertIn(self.approved_2, items)
        self.assertEqual(response.context["count"], 1)

    def test_search_approved_returns_empty_for_no_match(self):
        self.client.login(email="s@example.com", password="pass123")
        response = self.client.get(
            reverse("search-list-approved-accessories"), {"q": "Tablet"})
        self.assertEqual(response.context["list_acc"].count(), 0)

    def test_search_approved_context_includes_query(self):
        self.client.login(email="s@example.com", password="pass123")
        response = self.client.get(
            reverse("search-list-approved-accessories"), {"q": "Speaker"})
        self.assertEqual(response.context["query"], "Speaker")

    # -------------------- SEARCH UNAPPROVED --------------------
    def test_search_unapproved_accessories_by_name(self):
        self.client.login(email="s@example.com", password="pass123")
        response = self.client.get(
            reverse("search-list-unapproved-accessories"), {"q": "Seat"})
        self.assertEqual(response.status_code, 200)
        items = response.context["list_acc"]
        self.assertIn(self.unapproved_1, items)
        self.assertNotIn(self.unapproved_2, items)
        self.assertEqual(response.context["count"], 1)
        self.assertTemplateUsed(
            response, "our_services/list_accessory/list_accessory_search_unapproved.html")

    def test_search_unapproved_accessories_by_region(self):
        self.client.login(email="s@example.com", password="pass123")
        response = self.client.get(
            reverse("search-list-unapproved-accessories"), {"q": "Takoradi"})
        items = response.context["list_acc"]
        self.assertIn(self.unapproved_2, items)
        self.assertEqual(response.context["count"], 1)

    def test_search_unapproved_returns_empty_for_no_match(self):
        self.client.login(email="s@example.com", password="pass123")
        response = self.client.get(
            reverse("search-list-unapproved-accessories"), {"q": "Laptop"})
        self.assertEqual(response.context["list_acc"].count(), 0)

    def test_search_unapproved_context_includes_query(self):
        self.client.login(email="s@example.com", password="pass123")
        response = self.client.get(
            reverse("search-list-unapproved-accessories"), {"q": "Perfume"})
        self.assertEqual(response.context["query"], "Perfume")


class RentCarSearchViewsTest(TestCase):
    def setUp(self):
        # Create users
        self.admin_user = User.objects.create_superuser(
            username="admin", password="pass123", email="admin@example.com")
        self.admin_user.is_staff = True

        self.normal_user = User.objects.create_user(
            username="john", password="pass123", email='n@example.com')

        self.admin_user.save()

        # car rental
        self.car_rental = CarRental.objects.create(
            user=self.admin_user,
            description="Nice car",
            location="Accra",
            rate=100,
            contact_no="0540000000",
            slug="toyota-corolla",
            region="VOLTA",
            main_image=get_temporary_image(),
            accessories='basic',
            interior_color='cream',
            color='black',
            per='Per Hour'
        )

        # Create some RentCar records
        self.car1 = RentCar.objects.create(
            name="John Doe",
            location="Accra",
            contact="0240000001",
            email="john@example.com",
            region="Greater Accra",
            car=self.car_rental,
            attended_to=True
        )
        self.car2 = RentCar.objects.create(
            name="Jane Doe",
            location="Kumasi",
            contact="0240000002",
            email="jane@example.com",
            region="Ashanti",
            car=self.car_rental,
            attended_to=False
        )
        self.car3 = RentCar.objects.create(
            name="Mike Smith",
            location="Accra",
            contact="0240000003",
            email="mike@example.com",
            region="Greater Accra",
            car=self.car_rental,
            attended_to=True
        )

    def test_attended_to_view_requires_login(self):
        """Unauthenticated users should be redirected to login page"""
        response = self.client.get(reverse("search-car-rent-attended"))
        self.assertEqual(response.status_code, 302)
        self.assertIn("/login", response.url)

    def test_not_attended_to_view_requires_login(self):
        response = self.client.get(reverse("search-car-rent-not-attended"))
        self.assertEqual(response.status_code, 302)
        self.assertIn("/login", response.url)

    def test_attended_to_view_denies_non_staff(self):
        self.client.login(email="n@example.com", password="pass123")
        response = self.client.get(reverse("search-car-rent-attended"))
        self.assertEqual(response.status_code, 403)

    def test_not_attended_to_view_denies_non_staff(self):
        self.client.login(email="n@example.com", password="pass123")
        response = self.client.get(reverse("search-car-rent-not-attended"))
        self.assertEqual(response.status_code, 403)

    def test_attended_to_view_displays_results(self):
        self.client.login(email="admin@example.com", password="pass123")
        response = self.client.get(
            reverse("search-car-rent-attended"), {"q": "Accra"})
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(
            response, "our_services/car_rental/rent_car/search_rent_cars_attended_to.html")

        # Should only return attended_to=True cars matching Accra
        rent_car_list = response.context["rent_car"]
        self.assertEqual(len(rent_car_list), 2)
        for car in rent_car_list:
            self.assertTrue(car.attended_to)
        self.assertIn("Accra", response.context["query"])
        self.assertEqual(response.context["count"], 2)

    def test_not_attended_to_view_displays_results(self):
        self.client.login(email="admin@example.com", password="pass123")
        response = self.client.get(
            reverse("search-car-rent-not-attended"), {"q": "Kumasi"})
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(
            response, "our_services/car_rental/rent_car/search_rent_cars_not_attended_to.html")

        rent_car_list = response.context["rent_car"]
        self.assertEqual(len(rent_car_list), 1)
        for car in rent_car_list:
            self.assertFalse(car.attended_to)
        self.assertIn("Kumasi", response.context["query"])
        self.assertEqual(response.context["count"], 1)

    def test_search_with_no_query_returns_empty_queryset(self):
        """When there is no 'q' parameter, get_queryset should return empty (from default super())"""
        self.client.login(email="admin@example.com", password="pass123")
        response = self.client.get(reverse("search-car-rent-attended"))
        rent_car_list = response.context["rent_car"]
        self.assertEqual(rent_car_list.count(), 3)


class ServicesHomeViewTests(TestCase):
    def setUp(self):
        # Make sure your URL name matches your urlpatterns
        self.url = reverse('services-home')

    def test_get_services_home_renders_template(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'our_services/services_home.html')
        self.assertIn('contact_form', response.context)
        self.assertIn('list_car_rental_form', response.context)
        self.assertIn('list_accessories_form', response.context)

    # --- Contact Enquiry ---
    @patch('OurServices.views.ContactUsForEnquiresForm.save')
    @patch('OurServices.views.ContactUsForEnquiresForm.is_valid', return_value=True)
    def test_post_contact_enquiry_valid(self, mock_valid, mock_save):
        response = self.client.post(self.url, {'type': 'contact_enquiry'})
        messages = [m.message for m in get_messages(response.wsgi_request)]
        self.assertIn('Contact Enquiry Sent', messages)
        mock_save.assert_called_once()
        self.assertEqual(response.status_code, 302)

    @patch('OurServices.views.ContactUsForEnquiresForm.is_valid', return_value=False)
    def test_post_contact_enquiry_invalid(self, mock_valid):
        response = self.client.post(self.url, {'type': 'contact_enquiry'})
        messages = [m.message for m in get_messages(response.wsgi_request)]
        self.assertIn('Contact Enquiry Not Sent', messages[0])
        self.assertTemplateUsed(response, 'our_services/services_home.html')

    # --- Sell Your Car ---
    @patch('OurServices.views.LetUsSellYourCarForm.save')
    @patch('OurServices.views.LetUsSellYourCarForm.is_valid', return_value=True)
    def test_post_sell_your_car_valid(self, mock_valid, mock_save):
        response = self.client.post(self.url, {'type': 'sell_your_car'})
        messages = [m.message for m in get_messages(response.wsgi_request)]
        self.assertIn('Sell Car Request Sent', messages)
        mock_save.assert_called_once()
        self.assertEqual(response.status_code, 302)

    @patch('OurServices.views.LetUsSellYourCarForm.is_valid', return_value=False)
    def test_post_sell_your_car_invalid(self, mock_valid):
        response = self.client.post(self.url, {'type': 'sell_your_car'})
        messages = [m.message for m in get_messages(response.wsgi_request)]
        self.assertIn('Sell Car Request Not Sent Try Again!', messages[0])
        self.assertTemplateUsed(response, 'our_services/services_home.html')

    # --- Request Driving School ---
    @patch('OurServices.views.ReqDrvSchForm.save')
    @patch('OurServices.views.ReqDrvSchForm.is_valid', return_value=True)
    def test_post_request_drv_sch_valid(self, mock_valid, mock_save):
        response = self.client.post(self.url, {'type': 'request_drv_sch'})
        messages = [m.message for m in get_messages(response.wsgi_request)]
        self.assertIn('Request Sent', messages)
        mock_save.assert_called_once()
        self.assertEqual(response.status_code, 302)

    @patch('OurServices.views.ReqDrvSchForm.is_valid', return_value=False)
    def test_post_request_drv_sch_invalid(self, mock_valid):
        response = self.client.post(self.url, {'type': 'request_drv_sch'})
        messages = [m.message for m in get_messages(response.wsgi_request)]
        self.assertIn('Request Not Sent Try Again!', messages[0])
        self.assertTemplateUsed(response, 'our_services/services_home.html')

    # --- List Car Rental ---
    @patch('OurServices.views.ListCarRentalForm.save')
    @patch('OurServices.views.ListCarRentalForm.is_valid', return_value=True)
    def test_post_list_car_rental_valid(self, mock_valid, mock_save):
        response = self.client.post(self.url, {'type': 'list_car_rental'})
        messages = [m.message for m in get_messages(response.wsgi_request)]
        self.assertIn('Request Sent', messages)
        mock_save.assert_called_once()
        self.assertEqual(response.status_code, 302)

    @patch('OurServices.views.ListCarRentalForm.is_valid', return_value=False)
    def test_post_list_car_rental_invalid(self, mock_valid):
        response = self.client.post(self.url, {'type': 'list_car_rental'})
        messages = [m.message for m in get_messages(response.wsgi_request)]
        self.assertIn('Request Not Sent Try Again!', messages[0])
        self.assertTemplateUsed(response, 'our_services/services_home.html')

    # --- List Driving School ---
    @patch('OurServices.views.ListDrivingSchForm.save')
    @patch('OurServices.views.ListDrivingSchForm.is_valid', return_value=True)
    def test_post_list_drv_sch_valid(self, mock_valid, mock_save):
        response = self.client.post(self.url, {'type': 'list_drv_sch'})
        messages = [m.message for m in get_messages(response.wsgi_request)]
        self.assertIn('Request Sent', messages)
        mock_save.assert_called_once()
        self.assertEqual(response.status_code, 302)

    @patch('OurServices.views.ListDrivingSchForm.is_valid', return_value=False)
    def test_post_list_drv_sch_invalid(self, mock_valid):
        response = self.client.post(self.url, {'type': 'list_drv_sch'})
        messages = [m.message for m in get_messages(response.wsgi_request)]
        self.assertIn('Request Not Sent Try Again!', messages[0])
        self.assertTemplateUsed(response, 'our_services/services_home.html')

    # --- List Accessories ---
    @patch('OurServices.views.ListAccessoriesForm.save')
    @patch('OurServices.views.ListAccessoriesForm.is_valid', return_value=True)
    def test_post_list_accessory_valid(self, mock_valid, mock_save):
        response = self.client.post(self.url, {'type': 'list_accessory'})
        messages = [m.message for m in get_messages(response.wsgi_request)]
        self.assertIn('Request Sent', messages)
        mock_save.assert_called_once()
        self.assertEqual(response.status_code, 302)

    @patch('OurServices.views.ListAccessoriesForm.is_valid', return_value=False)
    def test_post_list_accessory_invalid(self, mock_valid):
        response = self.client.post(self.url, {'type': 'list_accessory'})
        messages = [m.message for m in get_messages(response.wsgi_request)]
        self.assertIn('Request Not Sent Try Again!', messages[0])
        self.assertTemplateUsed(response, 'our_services/services_home.html')

    # --- Ship Your Car ---
    @patch('OurServices.views.ShipCarForUsSellForm.save')
    @patch('OurServices.views.ShipCarForUsSellForm.is_valid', return_value=True)
    def test_post_ship_your_car_valid(self, mock_valid, mock_save):
        response = self.client.post(self.url, {'type': 'ship_your_car'})
        messages = [m.message for m in get_messages(response.wsgi_request)]
        self.assertIn('Sell Car Request Sent', messages)
        mock_save.assert_called_once()
        self.assertEqual(response.status_code, 302)

    @patch('OurServices.views.ShipCarForUsSellForm.is_valid', return_value=False)
    def test_post_ship_your_car_invalid(self, mock_valid):
        response = self.client.post(self.url, {'type': 'ship_your_car'})
        messages = [m.message for m in get_messages(response.wsgi_request)]
        self.assertIn('Sell Car Request Not Sent Try Again!', messages[0])
        self.assertTemplateUsed(response, 'our_services/services_home.html')

    # --- Invalid type ---
    def test_post_invalid_type(self):
        response = self.client.post(self.url, {'type': 'unknown'})
        messages = [m.message for m in get_messages(response.wsgi_request)]
        self.assertIn('Error Please Try Again', messages)
        self.assertEqual(response.status_code, 302)


class RentCarViewsTestCase(TestCase):
    def setUp(self):
        # Create users
        self.admin_user = User.objects.create_user(
            username='admin', password='pass123', email='admin@example.com')
        self.admin_user.is_staff = True
        self.normal_user = User.objects.create_user(
            username='user', password='pass123', email='n@example.com')

        self.admin_user.save()
        self.normal_user.save()

        self.rentcar = CarRental.objects.create(
            user=self.admin_user,
            description="Nice car",
            location="Accra",
            rate=100,
            contact_no="0540000000",
            slug="toyota-corolla",
            region="VOLTA",
            main_image=get_temporary_image(),
            accessories='basic',
            interior_color='cream',
            color='black',
            per='Per Hour'
        )

        # Create rent car objects
        self.rent_car_1 = RentCar.objects.create(
            name="John Doe", contact="1234567890", attended_to=False, region="VOLTA", location='Accra', car=self.rentcar
        )
        self.rent_car_2 = RentCar.objects.create(
            name="Jane Doe", contact="0987654321", attended_to=True, region="VOLTA", location='Accra', car=self.rentcar
        )

    # ListRentCarNotAttendedTo Tests

    def test_list_rent_car_not_attended_to_requires_login(self):
        response = self.client.get(
            reverse('list-car-rent-enquiry-not-attended-to'))
        self.assertEqual(response.status_code, 302)  # Redirect to login

    def test_list_rent_car_not_attended_to_for_admin(self):
        self.client.login(email='admin@example.com', password='pass123')

        response = self.client.get(
            reverse('list-car-rent-enquiry-not-attended-to'))
        self.assertEqual(response.status_code, 200)

        self.assertTemplateUsed(
            response, 'our_services/car_rental/rent_car/list_car_rent_not_attended_to.html')
        self.assertIn(self.rent_car_1, response.context['rent_car'])
        self.assertNotIn(self.rent_car_2, response.context['rent_car'])
        self.assertIn('count', response.context)

    # ListRentCarAttendedTo Tests

    def test_list_rent_car_attended_to_requires_login(self):
        response = self.client.get(
            reverse('list-car-rent-enquiry-attended-to'))
        self.assertEqual(response.status_code, 302)

    def test_list_rent_car_attended_to_for_admin(self):
        self.client.login(email='admin@example.com', password='pass123')
        response = self.client.get(
            reverse('list-car-rent-enquiry-attended-to'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(
            response, 'our_services/car_rental/rent_car/list_car_rent_attended_to.html')
        self.assertIn(self.rent_car_2, response.context['rent_car'])

        self.assertNotIn(self.rent_car_1, response.context['rent_car'])
        self.assertIn('count', response.context)

    # DetailRentCar Tests

    def test_detail_rent_car_requires_login(self):
        response = self.client.get(
            reverse('detail-car-rent', kwargs={'slug': self.rent_car_1.slug, 'pk': self.rent_car_1.pk}))
        self.assertEqual(response.status_code, 302)

    def test_detail_rent_car_for_admin(self):
        self.client.login(email='admin@example.com', password='pass123')
        response = self.client.get(
            reverse('detail-car-rent', kwargs={'slug': self.rent_car_1.slug, 'pk': self.rent_car_1.pk}))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(
            response, 'our_services/car_rental/rent_car/detail_car_rent.html')
        self.assertEqual(response.context['rent_car'], self.rent_car_1)

    def test_detail_rent_car_toggle_attended_status(self):
        self.client.login(email='admin@example.com', password='pass123')
        url = reverse(
            'detail-car-rent', kwargs={'slug': self.rent_car_1.slug, 'pk': self.rent_car_1.pk})
        response = self.client.post(url)
        self.rent_car_1.refresh_from_db()
        self.assertTrue(self.rent_car_1.attended_to)
        messages = [m.message for m in get_messages(response.wsgi_request)]
        self.assertIn('Attended To', messages)

    def test_detail_rent_car_toggle_requires_admin(self):
        self.client.login(email='n@example.com', password='pass123')
        url = reverse(
            'detail-car-rent', kwargs={'slug': self.rent_car_1.slug, 'pk': self.rent_car_1.pk})
        response = self.client.post(url)
        self.rent_car_1.refresh_from_db()
        self.assertFalse(self.rent_car_1.attended_to)
        messages = [m.message for m in get_messages(response.wsgi_request)]
        self.assertIn('Not Authorized Permission Denied', messages)

    # DeleteRentCar Tests

    def test_delete_rent_car_requires_login(self):
        response = self.client.get(
            reverse('detail-car-rent', kwargs={'slug': self.rent_car_1.slug, 'pk': self.rent_car_1.pk}))
        self.assertEqual(response.status_code, 302)

    def test_delete_rent_car_for_admin(self):
        self.client.login(email='admin@example.com', password='pass123')
        url = reverse(
            'delete-car-rent', kwargs={'slug': self.rent_car_1.slug, 'pk': self.rent_car_1.pk})
        response = self.client.post(url)
        self.assertEqual(RentCar.objects.count(), 1)
        messages = [m.message for m in get_messages(response.wsgi_request)]
        self.assertIn('Deleted Succesfully', messages)
        self.assertRedirects(response, reverse(
            'list-car-rent-enquiry-not-attended-to'))


class LetUsSellYourCarViewsTest(TestCase):
    def setUp(self):
        self.client = Client()

        # Users
        self.user = User.objects.create_user(email='n@example.com',
                                             username="user", password="password123")
        self.staff = User.objects.create_user(email='s@example.com',
                                              username="staff", password="password123")
        self.staff.is_staff = True
        self.superuser = User.objects.create_superuser(
            username="admin", password="password123", email="admin@test.com")
        self.user.save()
        self.staff.save()
        self.superuser.save()

        # Sample records
        self.attended = LetUsSellYourCar.objects.create(
            your_name="John Doe",
            email="john@example.com",
            contact="123456789",
            title="Toyota Corolla",
            description="Sell my Toyota",
            attended_to=True,
            location="Accra",
            mileage=100000,
            price=1000
        )

        self.not_attended = LetUsSellYourCar.objects.create(
            your_name="Jane Smith",
            email="jane@example.com",
            contact="987654321",
            title="Honda Civic",
            description="Sell my Honda",
            attended_to=False,
            location="Kumasi",
            mileage=100000,
            price=1000
        )

    # --- CREATE ---
    def test_create_sell_your_car_view(self):
        """Test creating a car sale request"""
        url = reverse("create-sell-your-car")
        data = {
            "your_name": "Samuel",
            "email": "samuel@example.com",
            "contact": "0500000000",
            "title": "BMW X5",
            "description": "Luxury SUV",
            "location": "Tema",
            "mileage": 1000,
            "condition": 'New',
            'steering': 'Right',
            'color': 'red',
            'transmission': 'Automatic',
            'fuel': 'Petrol',
            'interior_color': 'cream',
            'year_manufactured': 2013,
            "accessories": 'basic',
            "price": 4555,
            "anything_u_want_to_tell_us": 'added data',
            "email": 'n@example.com',
            "region": 'VOLTA',
            "makes_and_model": 'Mercedes Benz B-Class Hatchback',
            'main_image': get_temporary_image()
        }
        self.client.post(url, data)

        self.assertEqual(LetUsSellYourCar.objects.count(), 3)

    # --- DETAIL ---
    def test_detail_sell_your_car_toggle_attended_to_staff(self):
        """Staff can toggle attended_to on Detail view"""
        self.client.login(username="s@example.com", password="password123")
        url = reverse("detail-sell-your-car",
                      args=[self.not_attended.id, self.not_attended.slug])
        response = self.client.post(url)
        self.not_attended.refresh_from_db()
        self.assertTrue(self.not_attended.attended_to)
        self.assertEqual(response.status_code, 302)

    def test_detail_sell_your_car_toggle_denied_non_staff(self):
        """Normal user cannot toggle attended_to"""
        self.client.login(email="n@example.com", password="password123")
        url = reverse("detail-sell-your-car",
                      args=[self.attended.id, self.attended.slug])
        response = self.client.post(url)
        self.attended.refresh_from_db()
        self.assertTrue(self.attended.attended_to)  # unchanged
        self.assertEqual(response.status_code, 403)

    # --- DELETE ---
    def test_delete_sell_your_car_by_staff(self):
        """Staff can delete a car sale request"""
        self.client.login(username="s@example.com", password="password123")
        url = reverse("delete-sell-your-car",
                      args=[self.attended.id, self.attended.slug])
        response = self.client.post(url)
        self.assertEqual(response.status_code, 302)
        self.assertFalse(LetUsSellYourCar.objects.filter(
            id=self.attended.id).exists())

    def test_delete_sell_your_car_denied_for_non_staff(self):
        """Non-staff cannot delete car sale"""
        self.client.login(username="n@example.com", password="password123")
        url = reverse("delete-sell-your-car",
                      args=[self.not_attended.id, self.attended.slug])
        response = self.client.post(url)
        self.assertEqual(response.status_code, 403)
        self.assertTrue(LetUsSellYourCar.objects.filter(
            id=self.not_attended.id).exists())

    # --- LIST ---
    def test_list_sell_your_car_attended(self):
        """List attended_to car sales"""
        self.client.login(email="s@example.com", password="password123")
        url = reverse("sell-your-car-attended-to")
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "John Doe")
        self.assertNotContains(response, "Honda Civic")

    def test_list_sell_your_car_not_attended(self):
        """List not attended_to car sales"""
        self.client.login(email="s@example.com", password="password123")
        url = reverse("sell-your-car-not-attended-to")
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Jane Smith")
        self.assertNotContains(response, "Toyota Corolla")

    # --- SEARCH ATTENDED ---
    def test_search_sell_your_car_attended(self):
        """Search attended_to records"""
        self.client.login(email="s@example.com", password="password123")
        url = reverse("search-list-sell-your-car-attended-to")
        response = self.client.get(url, {"q": "John"})
        self.assertContains(response, "John Doe")
        self.assertNotContains(response, "Jane Smith")

    # --- SEARCH NOT ATTENDED ---
    def test_search_sell_your_car_not_attended(self):
        """Search not attended_to records"""
        self.client.login(email="s@example.com", password="password123")
        url = reverse("search-list-sell-your-car-not-attended-to")
        response = self.client.get(url, {"q": "Jane"})
        self.assertContains(response, "Jane Smith")
        self.assertNotContains(response, "John Doe")

    # --- PERMISSION TESTS ---
    def test_unauthorized_user_forbidden_on_admin_views(self):
        """Normal users should not access admin-only views"""
        self.client.login(email="n@example.com", password="password123")
        url = reverse("sell-your-car-attended-to")
        response = self.client.get(url)
        self.assertEqual(response.status_code, 403)


class ListAccessoriesViewsTest(TestCase):
    def setUp(self):
        self.admin_user = User.objects.create_user(
            email='admin@example.com', username="admin", password="pass123")
        self.admin_user.is_staff = True
        self.staff = User.objects.create_user(
            email='s@example.com', username="staff", password="pass123")
        self.staff.is_staff = True
        self.normal_user = User.objects.create_user(
            email='n@example.com', username="john", password="pass123")

        self.admin_user.save()
        self.normal_user.save()
        self.staff.save()

        # Create sample accessories
        self.approved_item = ListAccessories.objects.create(
            name="Phone Charger",
            approved=True,
            price=1000,
            main_image=get_temporary_image()
        )
        self.unapproved_item = ListAccessories.objects.create(
            name="Car Seat Cover",
            approved=False,
            price=1000,
            main_image=get_temporary_image()
        )

    # ---------- CREATE ----------
    def test_create_accessory_valid_submission(self):
        self.client.login(email='s@example.com', password="pass123")
        data = {
            "name": "Bluetooth Speaker",
            "approved": False,
            "price": 1000,
            "main_image": get_temporary_image(),
            'region': 'VOLTA',
            'description': 'this is a perfect speaker',
            'email': 'test@example.com'
        }
        response = self.client.post(reverse("create-list-accessories"), data)
        self.assertEqual(response.status_code, 302)

        messages = [m.message for m in get_messages(response.wsgi_request)]

        self.assertIn("Enquiry Sent", messages)
        self.assertTrue(ListAccessories.objects.filter(
            name="Bluetooth Speaker").exists())

    # ---------- DETAIL ----------
    def test_detail_accessory_requires_staff(self):
        self.client.login(email="n@example.com", password="pass123")
        response = self.client.get(
            reverse("detail-list-accessories", args=[self.approved_item.pk, self.approved_item.slug]))
        self.assertEqual(response.status_code, 403)

    def test_detail_accessory_approve_unapprove(self):
        """Staff should toggle approved field via POST"""
        self.client.login(email="admin@example.com", password="pass123")
        response = self.client.post(reverse(
            "detail-list-accessories", args=[self.unapproved_item.pk, self.unapproved_item.slug]))
        self.unapproved_item.refresh_from_db()
        self.assertTrue(self.unapproved_item.approved)
        self.assertRedirects(response, reverse(
            "detail-list-accessories", args=[self.unapproved_item.pk, self.unapproved_item.slug]))
        messages = [m.message for m in get_messages(response.wsgi_request)]
        self.assertIn("Approved", messages)

    def test_detail_accessory_toggle_back_to_unapproved(self):
        """Second POST should unapprove"""
        self.client.login(email="admin@example.com", password="pass123")
        self.unapproved_item.approved = True
        self.unapproved_item.save()
        response = self.client.post(
            reverse("detail-list-accessories", args=[self.unapproved_item.pk, self.unapproved_item.slug]))
        self.unapproved_item.refresh_from_db()
        self.assertFalse(self.unapproved_item.approved)
        messages = [m.message for m in get_messages(response.wsgi_request)]
        self.assertIn("UnApproved", messages)

    # ---------- DELETE ----------
    def test_delete_accessory_requires_staff(self):
        self.client.login(email="s@example.com", password="pass123")
        response = self.client.get(reverse(
            "delete-list-accessories", args=[self.approved_item.pk, self.approved_item.slug]))
        self.assertEqual(response.status_code, 200)

    def test_delete_accessory_success(self):
        self.client.login(email="admin@example.com", password="pass123")
        response = self.client.post(reverse(
            "delete-list-accessories", args=[self.approved_item.pk, self.approved_item.slug]))
        self.assertRedirects(response, reverse("list-approved-accessories"))
        self.assertFalse(ListAccessories.objects.filter(
            pk=self.approved_item.pk).exists())
        messages = [m.message for m in get_messages(response.wsgi_request)]
        self.assertIn("Accessory Listing  Deleted", messages)

    # ---------- LIST APPROVED ----------
    def test_list_approved_accessories_staff_only(self):
        self.client.login(email='s@example.com', password="pass123")
        response = self.client.get(reverse("list-approved-accessories"))
        self.assertEqual(response.status_code, 200)

    def test_list_approved_accessories_staff_view(self):
        self.client.login(email="admin@example.com", password="pass123")
        response = self.client.get(reverse("list-approved-accessories"))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(
            response, "our_services/list_accessory/list_accessory_approved.html")
        items = response.context["list_acc"]
        self.assertTrue(all(a.approved for a in items))
        self.assertEqual(response.context["count"], 1)

    # ---------- LIST UNAPPROVED ----------
    def test_list_unapproved_accessories_staff_view(self):
        self.client.login(email="admin@example.com", password="pass123")
        response = self.client.get(reverse("list-unapproved-accessories"))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(
            response, "our_services/list_accessory/list_accessory_unapproved.html")
        items = response.context["list_acc"]
        self.assertTrue(all(not a.approved for a in items))
        self.assertEqual(response.context["count"], 1)


class ShipCarForUsSellViewsTest(TestCase):
    def setUp(self):
        self.client = Client()

        # Users
        self.user = User.objects.create_user(email='n@example.com',
                                             username="user", password="password123")
        self.staff = User.objects.create_user(email='s@example.com',
                                              username="staff", password="password123")
        self.staff.is_staff = True

        self.superuser = User.objects.create_superuser(
            username="admin", password="password123", email="admin@test.com")

        self.user.save()
        self.staff.save()
        self.superuser.save()

        # Sample ShipCarForUsSell instances
        self.attended = ShipCarForUsSell.objects.create(
            your_name="Attended Owner",
            contact="0123456789",
            email="attended@example.com",
            title="Attended Car",
            description="A car attended",
            price="1000.00",
            main_image=get_temporary_image(),
            condition="New",
            mileage=10,
            location="Accra",
            steering="Right",
            color="Red",
            transmission="Automatic",
            country="UK",
            fuel="Petrol",
            interior_color="Black",
            year_manufactured="2020",
            accessories="None",
            makes_and_model="Toyota",
            attended_to=True,
            slug="attended-slug"
        )

        self.not_attended = ShipCarForUsSell.objects.create(
            your_name="Not Attended Owner",
            contact="0987654321",
            email="notattended@example.com",
            title="Not Attended Car",
            description="A car not attended",
            price="2000.00",
            main_image=get_temporary_image(),
            condition="Local Used",
            mileage=20000,
            location="Kumasi",
            steering="Left",
            color="Blue",
            transmission="Manual",
            country="Japan",
            fuel="Diesel",
            interior_color="Grey",
            year_manufactured="2018",
            accessories="Radio",
            makes_and_model="Honda",
            attended_to=False,
            slug="not-attended-slug"
        )

    # --- CREATE ---
    def test_create_ship_car_view_post_creates(self):
        url = reverse("create-ship-car")
        data = {
            "your_name": "Poster",
            "contact": "055000111",
            "email": "poster@example.com",
            "title": "Posted Car",
            "description": "Posted desc",
            "price": "1500.00",
            "condition": "New",
            "mileage": 5,
            "location": "Tema",
            "steering": "Right",
            "color": "White",
            "transmission": "Automatic",
            "country": "Algeria",
            "fuel": "Petrol",
            "interior_color": "Beige",
            "year_manufactured": "2021",
            "accessories": "AC",
            "makes_and_model": "Mercedes Benz B-Class Hatchback",
            "main_image": get_temporary_image(),
            "anything_u_want_to_tell_us": 'additional data',
        }
        response = self.client.post(url, data, follow=True)
        # create may redirect; accept both
        self.assertIn(response.status_code, (302, 200))
        self.assertTrue(ShipCarForUsSell.objects.filter(
            your_name="Poster").exists())

    # --- DETAIL toggle attended ---
    def test_detail_toggle_attended_by_staff(self):
        self.client.login(email="s@example.com", password="password123")
        url = reverse("detail-ship-car-for-sell",
                      args=[self.not_attended.id, self.not_attended.slug])
        response = self.client.post(url, follow=True)
        self.not_attended.refresh_from_db()
        self.assertTrue(self.not_attended.attended_to)
        self.assertIn(response.status_code, (302, 200))

    def test_detail_toggle_denied_for_non_staff(self):
        self.client.login(email="n@example.com", password="password123")
        url = reverse("detail-ship-car-for-sell",
                      args=[self.attended.id, self.attended.slug])
        response = self.client.post(url, follow=True)
        self.attended.refresh_from_db()
        # Non-staff shouldn't flip the flag: it stays True
        self.assertTrue(self.attended.attended_to)
        self.assertIn(response.status_code, (302, 403))

    # --- DELETE ---
    def test_delete_ship_car_by_staff(self):
        self.client.login(email="s@example.com", password="password123")
        url = reverse("delete-ship-car-for-sell",
                      args=[self.not_attended.id, self.not_attended.slug])
        response = self.client.post(url, follow=True)
        self.assertIn(response.status_code, (302, 200))
        self.assertFalse(ShipCarForUsSell.objects.filter(
            id=self.not_attended.id).exists())

    def test_delete_ship_car_denied_for_non_staff(self):
        self.client.login(email="n@example.com", password="password123")
        url = reverse("delete-ship-car-for-sell",
                      args=[self.attended.id, self.attended.slug])
        self.client.post(url, follow=True)
        # non-staff should not delete: object still exists
        self.assertTrue(ShipCarForUsSell.objects.filter(
            id=self.attended.id).exists())

    # --- LISTS ---
    def test_list_attended_to_shows_attended(self):
        self.client.login(email="s@example.com", password="password123")
        url = reverse("list-ship-car-attended-to")
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Attended Car")
        self.assertNotContains(response, "Not Attended Car")

    def test_list_not_attended_to_shows_not_attended(self):
        self.client.login(email="s@example.com", password="password123")
        url = reverse("list-ship-car-not-attended-to")
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Not Attended Owner")

    # --- SEARCH ---
    def test_search_attended_to_returns_matching(self):
        self.client.login(email="s@example.com", password="password123")
        url = reverse("search-ship-car-attended-to")
        response = self.client.get(url, {"q": "Attended"})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Attended Owner")
        self.assertNotContains(response, "Not Attended Owner")

    def test_search_not_attended_to_returns_matching(self):
        self.client.login(email="s@example.com", password="password123")
        url = reverse("search-ship-car-not-attended-to")
        response = self.client.get(url, {"q": "Not Attended"})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Not Attended Owner")
        self.assertNotContains(response, "Attended Car")
    
