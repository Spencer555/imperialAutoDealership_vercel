from django.db.models.signals import pre_save
from django.dispatch import receiver
from django.db.models import ImageField
from utils.image_utils import compress_image  # Import global function
from django.apps import apps
import os
from Cars.models import Car
from django.db.models.signals import post_save

@receiver(pre_save)
def compress_uploaded_images(sender, instance, **kwargs):
    """
    Automatically compresses all ImageField uploads across ALL Django apps.
    """
    if not apps.is_installed(sender._meta.app_label):
        return  # Ignore apps that are not installed

    for field in instance._meta.fields:
        try:
            if isinstance(field, ImageField):
                image = getattr(instance, field.name)
                if image:
                    compressed_image = compress_image(image)
                    setattr(instance, field.name, compressed_image)
        except FileNotFoundError:
            return  # Skip if the image file is not found




if os.environ.get("DISABLE_SIGNALS") != "True":
    post_save.connect(compress_uploaded_images, sender=Car)
