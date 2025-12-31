from django.test import TestCase
from django.db.models.signals import pre_save
from unittest.mock import patch, MagicMock
from django.db import models
from core.signals import compress_uploaded_images


class DummyModel(models.Model):
    image = models.ImageField(upload_to="test_images/", null=True, blank=True)

    class Meta:
        app_label = "testapp"


class CompressImageSignalTest(TestCase):
    def setUp(self):
        self.instance = DummyModel()
 
    @patch("core.signals.apps.is_installed", return_value=True)
    @patch("core.signals.compress_image")
    def test_compress_image_called_for_imagefield(self, mock_compress, mock_is_installed):
        """Ensure compress_image() is called for ImageField instances."""
        mock_image = MagicMock(name="mock_image")
        mock_compress.return_value = "compressed_image"

        mock_field = MagicMock()
        mock_field.name = "image"
        mock_field.__class__ = models.ImageField

        mock_sender = MagicMock()
        mock_sender._meta.get_fields.return_value = [mock_field]
        mock_sender._meta.app_label = "testapp"

        self.instance.image = mock_image

        compress_uploaded_images(mock_sender, self.instance)

        mock_compress.assert_called_once_with(mock_image)
        self.assertEqual(self.instance.image, "compressed_image")

    @patch("core.signals.compress_image")
    def test_does_not_call_if_no_image(self, mock_compress):
        """Ensure compression is skipped if no image is set."""
        self.instance.image = None
        compress_uploaded_images(DummyModel, self.instance)
        mock_compress.assert_not_called()

    @patch("core.signals.apps.is_installed")
    def test_skips_if_app_not_installed(self, mock_is_installed):
        """Ensure the function exits early if app is not installed."""
        mock_is_installed.return_value = False
        mock_image = MagicMock(name="mock_image")
        self.instance.image = mock_image

        with patch("core.signals.compress_image") as mock_compress:
            compress_uploaded_images(DummyModel, self.instance)
            mock_compress.assert_not_called()

    def test_signal_connected(self):
        """Ensure compress_uploaded_images is connected to pre_save signal."""
        receivers = [r[1]() for r in pre_save.receivers]
        self.assertIn(compress_uploaded_images, receivers)
