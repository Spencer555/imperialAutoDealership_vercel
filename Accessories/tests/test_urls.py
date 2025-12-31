from django.test import SimpleTestCase
from django.urls import reverse, resolve
from Accessories import views


class TestAccessoriesUrls(SimpleTestCase):

    def test_create_accessory_url_resolves(self):
        url = reverse('create-accessory')
        self.assertEqual(resolve(url).func.view_class, views.CreateAccessories)

    def test_list_accessory_url_resolves(self):
        url = reverse('list-accessory')
        self.assertEqual(resolve(url).func.view_class, views.ListAccessories)

    def test_update_accessory_url_resolves(self):
        url = reverse('update-accessory', args=[1, 'slug'])
        self.assertEqual(resolve(url).func.view_class, views.UpdateAccessories)

    def test_delete_accessory_url_resolves(self):
        url = reverse('delete-accessory', args=[1, 'slug'])
        self.assertEqual(resolve(url).func.view_class, views.DeleteAccessories)

    def test_detail_accessory_url_resolves(self):
        url = reverse('detail-accessory', args=[1, 'slug'])
        self.assertEqual(resolve(url).func.view_class, views.DetailAccessories)
