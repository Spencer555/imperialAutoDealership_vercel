from PIL import Image
from io import BytesIO
from django.core.files.base import ContentFile

def compress_image(image, max_size=(800, 800), quality=70):
    """
    Compress and optimize an image.
    - Converts PNGs to JPEG to reduce size.
    - Resizes while maintaining aspect ratio.
    - Adjusts quality to balance file size and clarity.
    """
    if not image:
        return image  # No image, return as is.

    img = Image.open(image)

    # Convert PNGs to JPEG (avoids large file sizes with transparency)
    if img.mode in ("RGBA", "P"):
        img = img.convert("RGB")

    # Resize while maintaining aspect ratio
    img.thumbnail(max_size)

    # Save compressed image to memory
    img_io = BytesIO()
    img.save(img_io, format="JPEG", quality=quality)

    # Replace image with compressed version
    return ContentFile(img_io.getvalue(), image.name)
