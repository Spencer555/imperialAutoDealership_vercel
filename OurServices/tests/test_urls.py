from django.test import TestCase
from django.urls import reverse, resolve
from OurServices.views import (
    # contact enquires
    DeleteContactUsForEnquires,
    DetailContactUsForEnquires,
    ListContactUsForEnquiresAttended,
    ListContactUsForEnquiresNotAttended,
    # contact enquires search
    ContactEnquiryAttendedToEnquirySearch,
    ContactEnquiryNotAttendedToEnquirySearch,
    # let us sell your car
    CreateLetUsSellYourCar,
    DeleteLetUsSellYourCar,
    DetailLetUsSellYourCar,
    ListLetUsSellYourCarAttendedTo,
    ListLetUsSellYourCarNotAttendedTo,
    # let us sell your car search
    LetUsSellYourCarSearchAttendedTo,
    LetUsSellYourCarSearchNotAttendedTo,
    # ship car for us to sell
    CreateShipCarForUsSell,
    DeleteShipCarForUsSell,
    DetailShipCarForUsSell,
    ListShipCarForUsSellAttendedTo,
    ListShipCarForUsSellNotAttendedTo,
    # ship car for us to sell search
    ShipCarForUsSellSearchAttendedTo,
    ShipCarForUsSellSearchNotAttendedTo,
    # car rentals
    CreateCarRentals,
    DeleteCarRentals,
    ListCarRentals,
    UpdateCarRentals,
    DetailCarRentals,
    # rent car
    ListRentCarNotAttendedTo,
    ListRentCarAttendedTo,
    DeleteRentCar,
    DetailRentCar,
    # search rent car
    RentCarSearchAttendedTo,
    RentCarSearchNotAttendedTo,
    ServicesHome,
    # Accessories Listing
    DeleteListAccessories,
    DetailListAccessories,
    ListAccessoriesApproved,
    ListAccessoriesUnApproved,
    # Accessories Listing search
    SearchApprovedListAccessories,
    SearchUnApprovedListAccessories,
    #  Driving Sch Listing
    DeleteListDrivingSch,
    DetailListDrivingSch,
    ListDrivingSchApproved,
    ListDrivingSchUnApproved,
    #  Driving Sch Listing Search
    SearchUnApprovedListDrivingSch,
    SearchApprovedListDrivingSch,
    #  Driving Student Listing
    DetailRequestDrivingSch,
    DeleteRequestDrivingSch,
    RequestDrivingSchApproved,
    RequestDrivingSchUnApproved,
    #  Driving Student Listing Search
    SearchApprovedRequestDrivingSch,
    SearchUnApprovedRequestDrivingSch,
    #  Listing car rental
    DetailListingCarRental,
    DeleteListingCarRental,
    ListingCarRentalApproved,
    ListingCarRentalUnApproved,
    #  Listing car rental search
    SearchApprovedListingCarRental,
    SearchUnApprovedListingCarRental,
)


class TestOurServicesURLs(TestCase):
    """Unit tests for all OurServices URL routes."""

    def test_list_contact_enquiry_attended_to_url_resolves(self):
        url = reverse("list-contact-enquiry-attended-to")
        self.assertEqual(resolve(url).func.view_class,ListContactUsForEnquiresAttended)
        response = self.client.get(url)
        self.assertIn(response.status_code, [200, 302])

    def test_list_contact_enquiry_not_attended_to_url_resolves(self):
        url = reverse("list-contact-enquiry-not-attended-to")
        self.assertEqual(resolve(url).func.view_class,ListContactUsForEnquiresNotAttended)
        response = self.client.get(url)
        self.assertIn(response.status_code, [200, 302])

    def test_detail_contact_enquiry_url_resolves(self):
        url = reverse("detail-contact-enquiry-to", args=[1, "sample-slug"])
        self.assertEqual(resolve(url).func.view_class,DetailContactUsForEnquires)
        response = self.client.get(url)
        # May 404 if object missing
        self.assertIn(response.status_code, [200, 302, 404])

    def test_delete_contact_enquiry_url_resolves(self):
        url = reverse("delete-contact-enquiry", args=[1, "sample-slug"])
        self.assertEqual(resolve(url).func.view_class,DeleteContactUsForEnquires)
        response = self.client.get(url)
        self.assertIn(response.status_code, [200, 302, 404])

    def test_create_sell_your_car_url_resolves(self):
        url = reverse("create-sell-your-car")
        self.assertEqual(resolve(url).func.view_class,CreateLetUsSellYourCar)
        response = self.client.get(url)
        self.assertIn(response.status_code, [200, 302])

    def test_list_sell_your_car_attended_to_url_resolves(self):
        url = reverse("sell-your-car-attended-to")
        self.assertEqual(resolve(url).func.view_class,ListLetUsSellYourCarAttendedTo)
        response = self.client.get(url)
        self.assertIn(response.status_code, [200, 302])

    def test_list_sell_your_car_not_attended_to_url_resolves(self):
        url = reverse("sell-your-car-not-attended-to")
        self.assertEqual(resolve(url).func.view_class,ListLetUsSellYourCarNotAttendedTo)
        response = self.client.get(url)
        self.assertIn(response.status_code, [200, 302])

    def test_create_ship_car_for_us_sell_url_resolves(self):
        url = reverse("create-ship-car")
        self.assertEqual(resolve(url).func.view_class,CreateShipCarForUsSell)
        response = self.client.get(url)
        self.assertIn(response.status_code, [200, 302])

    def test_list_ship_car_attended_to_url_resolves(self):
        url = reverse("list-ship-car-attended-to")
        self.assertEqual(resolve(url).func.view_class,ListShipCarForUsSellAttendedTo)
        response = self.client.get(url)
        self.assertIn(response.status_code, [200, 302])

    def test_list_ship_car_not_attended_to_url_resolves(self):
        url = reverse("list-ship-car-not-attended-to")
        self.assertEqual(resolve(url).func.view_class,ListShipCarForUsSellNotAttendedTo)
        response = self.client.get(url)
        self.assertIn(response.status_code, [200, 302])

    def test_list_car_rental_url_resolves(self):
        url = reverse("list-car-rental")
        self.assertEqual(resolve(url).func.view_class, ListCarRentals)
        response = self.client.get(url)
        self.assertIn(response.status_code, [200, 302])

    def test_list_approved_accessories_url_resolves(self):
        url = reverse("list-approved-accessories")
        self.assertEqual(resolve(url).func.view_class,ListAccessoriesApproved)
        response = self.client.get(url)
        self.assertIn(response.status_code, [200, 302])

    def test_list_unapproved_accessories_url_resolves(self):
        url = reverse("list-unapproved-accessories")
        self.assertEqual(resolve(url).func.view_class,ListAccessoriesUnApproved)
        response = self.client.get(url)
        self.assertIn(response.status_code, [200, 302])

    def test_list_approved_drv_sch_url_resolves(self):
        url = reverse("list-approved-drv-sch")
        self.assertEqual(resolve(url).func.view_class,ListDrivingSchApproved)
        response = self.client.get(url)
        self.assertIn(response.status_code, [200, 302])

    def test_list_unapproved_drv_sch_url_resolves(self):
        url = reverse("list-unapproved-drv-sch")
        self.assertEqual(resolve(url).func.view_class,ListDrivingSchUnApproved)
        response = self.client.get(url)
        self.assertIn(response.status_code, [200, 302])

    def test_request_driving_sch_approved_url_resolves(self):
        url = reverse("approved-req-drv-sch")
        self.assertEqual(resolve(url).func.view_class,RequestDrivingSchApproved)
        response = self.client.get(url)
        self.assertIn(response.status_code, [200, 302])

    def test_request_driving_sch_unapproved_url_resolves(self):
        url = reverse("unapproved-req-drv-sch")
        self.assertEqual(resolve(url).func.view_class,RequestDrivingSchUnApproved)
        response = self.client.get(url)
        self.assertIn(response.status_code, [200, 302])

    def test_list_approved_car_rental_url_resolves(self):
        url = reverse("list-approved-car-rental")
        self.assertEqual(resolve(url).func.view_class,ListingCarRentalApproved)
        response = self.client.get(url)
        self.assertIn(response.status_code, [200, 302])

    def test_list_unapproved_car_rental_url_resolves(self):
        url = reverse("list-unapproved-car-rental")
        self.assertEqual(resolve(url).func.view_class,ListingCarRentalUnApproved)
        response = self.client.get(url)
        self.assertIn(response.status_code, [200, 302])

    def test_contact_enquiry_search_attended_to(self):
        url = reverse("search-contact-enquiry-attended-to")
        self.assertEqual(resolve(url).func.view_class,ContactEnquiryAttendedToEnquirySearch)
        response = self.client.get(url)
        self.assertIn(response.status_code, [200, 302])

    def test_contact_enquiry_search_not_attended_to(self):
        url = reverse("search-contact-enquiry-not-attended-to")
        self.assertEqual(resolve(url).func.view_class,ContactEnquiryNotAttendedToEnquirySearch)
        response = self.client.get(url)
        self.assertIn(response.status_code, [200, 302])

    # ---------------- Let Us Sell Your Car ----------------
    def test_detail_sell_your_car(self):
        url = reverse("detail-sell-your-car", args=[1, "sample-slug"])
        self.assertEqual(resolve(url).func.view_class,DetailLetUsSellYourCar)
        response = self.client.get(url)
        self.assertIn(response.status_code, [200, 302, 404])

    def test_delete_sell_your_car(self):
        url = reverse("delete-sell-your-car", args=[1, "sample-slug"])
        self.assertEqual(resolve(url).func.view_class,DeleteLetUsSellYourCar)
        response = self.client.get(url)
        self.assertIn(response.status_code, [200, 302, 404])

    def test_search_sell_your_car_attended_to(self):
        url = reverse("search-list-sell-your-car-attended-to")
        self.assertEqual(resolve(url).func.view_class,LetUsSellYourCarSearchAttendedTo)
        response = self.client.get(url)
        self.assertIn(response.status_code, [200, 302])

    def test_search_sell_your_car_not_attended_to(self):
        url = reverse("search-list-sell-your-car-not-attended-to")
        self.assertEqual(resolve(url).func.view_class,LetUsSellYourCarSearchNotAttendedTo)
        response = self.client.get(url)
        self.assertIn(response.status_code, [200, 302])

    # ---------------- Ship Car For Us To Sell ----------------
    def test_detail_ship_car_for_us_sell(self):
        url = reverse("detail-ship-car-for-sell", args=[1, "sample-slug"])
        self.assertEqual(resolve(url).func.view_class,DetailShipCarForUsSell)
        response = self.client.get(url)
        self.assertIn(response.status_code, [200, 302, 404])

    def test_delete_ship_car_for_us_sell(self):
        url = reverse("delete-ship-car-for-sell", args=[1, "sample-slug"])
        self.assertEqual(resolve(url).func.view_class,DeleteShipCarForUsSell)
        response = self.client.get(url)
        self.assertIn(response.status_code, [200, 302, 404])

    def test_search_ship_car_attended_to(self):
        url = reverse("search-ship-car-attended-to")
        self.assertEqual(resolve(url).func.view_class,ShipCarForUsSellSearchAttendedTo)
        response = self.client.get(url)
        self.assertIn(response.status_code, [200, 302])

    def test_search_ship_car_not_attended_to(self):
        url = reverse("search-ship-car-not-attended-to")
        self.assertEqual(resolve(url).func.view_class,ShipCarForUsSellSearchNotAttendedTo)
        response = self.client.get(url)
        self.assertIn(response.status_code, [200, 302])

    # ---------------- Car Rentals ----------------
    def test_create_car_rental(self):
        url = reverse("create-car-rental")
        self.assertEqual(resolve(url).func.view_class, CreateCarRentals)
        response = self.client.get(url)
        self.assertIn(response.status_code, [200, 302])

    def test_detail_car_rental(self):
        url = reverse("detail-car-rental", args=["slug", 1])
        self.assertEqual(resolve(url).func.view_class, DetailCarRentals)
        response = self.client.get(url)
        self.assertIn(response.status_code, [200, 302, 404])

    def test_update_car_rental(self):
        url = reverse("update-car-rental", args=["slug", 1])
        self.assertEqual(resolve(url).func.view_class, UpdateCarRentals)
        response = self.client.get(url)
        self.assertIn(response.status_code, [200, 302, 404])

    def test_delete_car_rental(self):
        url = reverse("delete-car-rental", args=["slug", 1])
        self.assertEqual(resolve(url).func.view_class, DeleteCarRentals)
        response = self.client.get(url)
        self.assertIn(response.status_code, [200, 302, 404])

    # ---------------- Rent Car ----------------
    def test_list_rent_car_attended_to(self):
        url = reverse("list-car-rent-enquiry-attended-to")
        self.assertEqual(resolve(url).func.view_class,ListRentCarAttendedTo)
        response = self.client.get(url)
        self.assertIn(response.status_code, [200, 302])

    def test_list_rent_car_not_attended_to(self):
        url = reverse("list-car-rent-enquiry-not-attended-to")
        self.assertEqual(resolve(url).func.view_class,ListRentCarNotAttendedTo)
        response = self.client.get(url)
        self.assertIn(response.status_code, [200, 302])

    def test_detail_rent_car(self):
        url = reverse("detail-car-rent", args=["slug", 1])
        self.assertEqual(resolve(url).func.view_class, DetailRentCar)
        response = self.client.get(url)
        self.assertIn(response.status_code, [200, 302, 404])

    def test_delete_rent_car(self):
        url = reverse("delete-car-rent", args=["slug", 1])
        self.assertEqual(resolve(url).func.view_class, DeleteRentCar)
        response = self.client.get(url)
        self.assertIn(response.status_code, [200, 302, 404])

    def test_search_rent_car_attended(self):
        url = reverse("search-car-rent-attended")
        self.assertEqual(resolve(url).func.view_class,RentCarSearchAttendedTo)
        response = self.client.get(url)
        self.assertIn(response.status_code, [200, 302])

    def test_search_rent_car_not_attended(self):
        url = reverse("search-car-rent-not-attended")
        self.assertEqual(resolve(url).func.view_class,RentCarSearchNotAttendedTo)
        response = self.client.get(url)
        self.assertIn(response.status_code, [200, 302])

    def test_services_home(self):
        url = reverse("services-home")
        self.assertEqual(resolve(url).func.view_class, ServicesHome)
        response = self.client.get(url)
        self.assertIn(response.status_code, [200, 302])

    # ---------------- Accessories ----------------
    def test_detail_accessory(self):
        url = reverse("detail-list-accessories", args=[1, "slug"])
        self.assertEqual(resolve(url).func.view_class,DetailListAccessories)
        response = self.client.get(url)
        self.assertIn(response.status_code, [200, 302, 404])

    def test_delete_accessory(self):
        url = reverse("delete-list-accessories", args=[1, "slug"])
        self.assertEqual(resolve(url).func.view_class,DeleteListAccessories)
        response = self.client.get(url)
        self.assertIn(response.status_code, [200, 302, 404])

    def test_search_approved_accessories(self):
        url = reverse("search-list-approved-accessories")
        self.assertEqual(resolve(url).func.view_class,SearchApprovedListAccessories)
        response = self.client.get(url)
        self.assertIn(response.status_code, [200, 302])

    def test_search_unapproved_accessories(self):
        url = reverse("search-list-unapproved-accessories")
        self.assertEqual(resolve(url).func.view_class,SearchUnApprovedListAccessories)
        response = self.client.get(url)
        self.assertIn(response.status_code, [200, 302])

    # ---------------- Driving School ----------------
    def test_detail_driving_sch(self):
        url = reverse("detail-list-drv-sch", args=[1, "slug"])
        self.assertEqual(resolve(url).func.view_class,DetailListDrivingSch)
        response = self.client.get(url)
        self.assertIn(response.status_code, [200, 302, 404])

    def test_delete_driving_sch(self):
        url = reverse("delete-list-drv-sch", args=[1, "slug"])
        self.assertEqual(resolve(url).func.view_class,DeleteListDrivingSch)
        response = self.client.get(url)
        self.assertIn(response.status_code, [200, 302, 404])

    def test_search_approved_driving_sch(self):
        url = reverse("search-list-approved-drv-sch")
        self.assertEqual(resolve(url).func.view_class,SearchApprovedListDrivingSch)
        response = self.client.get(url)
        self.assertIn(response.status_code, [200, 302])

    def test_search_unapproved_driving_sch(self):
        url = reverse("search-list-unapproved-drv-sch")
        self.assertEqual(resolve(url).func.view_class,SearchUnApprovedListDrivingSch)
        response = self.client.get(url)
        self.assertIn(response.status_code, [200, 302])

    # ---------------- Driving Student ----------------
    def test_detail_request_driving_sch(self):
        url = reverse("detail-req-drv-sch", args=[1, "slug"])
        self.assertEqual(resolve(url).func.view_class,DetailRequestDrivingSch)
        response = self.client.get(url)
        self.assertIn(response.status_code, [200, 302, 404])

    def test_delete_request_driving_sch(self):
        url = reverse("delete-req-drv-sch", args=[1, "slug"])
        self.assertEqual(resolve(url).func.view_class,DeleteRequestDrivingSch)
        response = self.client.get(url)
        self.assertIn(response.status_code, [200, 302, 404])

    def test_search_approved_request_driving_sch(self):
        url = reverse("search-approved-req-drv-sch")
        self.assertEqual(resolve(url).func.view_class,SearchApprovedRequestDrivingSch)
        response = self.client.get(url)
        self.assertIn(response.status_code, [200, 302])

    def test_search_unapproved_request_driving_sch(self):
        url = reverse("search-unapproved-req-drv-sch")
        self.assertEqual(resolve(url).func.view_class,SearchUnApprovedRequestDrivingSch)
        response = self.client.get(url)
        self.assertIn(response.status_code, [200, 302])

    # ---------------- Listing Car Rental ----------------
    def test_detail_listing_car_rental(self):
        url = reverse("detail-list-car-rental", args=[1, "slug"])
        self.assertEqual(resolve(url).func.view_class,DetailListingCarRental)
        response = self.client.get(url)
        self.assertIn(response.status_code, [200, 302, 404])

    def test_delete_listing_car_rental(self):
        url = reverse("delete-list-car-rental", args=[1, "slug"])
        self.assertEqual(resolve(url).func.view_class,DeleteListingCarRental)
        response = self.client.get(url)
        self.assertIn(response.status_code, [200, 302, 404])

    def test_search_approved_listing_car_rental(self):
        url = reverse("search-list-approved-car-rental")
        self.assertEqual(resolve(url).func.view_class,SearchApprovedListingCarRental)
        response = self.client.get(url)
        self.assertIn(response.status_code, [200, 302])

    def test_search_unapproved_listing_car_rental(self):
        url = reverse("search-list-unapproved-car-rental")
        self.assertEqual(resolve(url).func.view_class,SearchUnApprovedListingCarRental)
        response = self.client.get(url)
        self.assertIn(response.status_code, [200, 302])
