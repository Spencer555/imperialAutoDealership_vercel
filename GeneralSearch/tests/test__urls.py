from django.test import SimpleTestCase
from django.urls import reverse, resolve
from GeneralSearch.views import CarSearch, AccessoriesSearch, RentalCarsSearch


class TestSearchUrls(SimpleTestCase):

    def test_search_cars_url_resolves(self):
        url = reverse("search-cars")
        self.assertEqual(resolve(url).func.view_class, CarSearch)

    def test_search_accessories_url_resolves(self):
        url = reverse("search-accessories")
        self.assertEqual(resolve(url).func.view_class, AccessoriesSearch)

    def test_search_rentals_url_resolves(self):
        url = reverse("search-rentals")
        self.assertEqual(resolve(url).func.view_class, RentalCarsSearch)
