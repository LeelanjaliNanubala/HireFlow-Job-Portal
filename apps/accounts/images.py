"""Profile picture processing: verify it is a real image, strip hidden metadata, shrink it."""
import io

from django.core.files.base import ContentFile
from django.core.exceptions import ValidationError
from PIL import Image, ImageOps, UnidentifiedImageError

ALLOWED_FORMATS = {'JPEG', 'PNG', 'WEBP'}
MAX_SIDE = 512          # pictures are shrunk to at most 512 x 512 pixels
MAX_PIXELS = 25_000_000  # refuse enormous images


def process_profile_picture(upload, max_mb=2):
    """Validate an uploaded image and return a clean JPEG ContentFile (no EXIF/GPS data)."""
    if upload.size > max_mb * 1024 * 1024:
        raise ValidationError(f'The picture is too large. Maximum size is {max_mb} MB.')
    try:
        upload.seek(0)
        image = Image.open(upload)
        if image.format not in ALLOWED_FORMATS:
            raise ValidationError('Only JPG, PNG and WebP pictures are allowed.')
        if image.width * image.height > MAX_PIXELS:
            raise ValidationError('The picture has too many pixels. Please use a smaller image.')
        image.load()
    except ValidationError:
        raise
    except (UnidentifiedImageError, OSError, ValueError, Image.DecompressionBombError):
        raise ValidationError('This file is not a valid image.')
    image = ImageOps.exif_transpose(image)
    if image.mode in ('RGBA', 'LA', 'P'):
        image = image.convert('RGBA')
        background = Image.new('RGB', image.size, (255, 255, 255))
        background.paste(image, mask=image.split()[-1])
        image = background
    else:
        image = image.convert('RGB')
    image.thumbnail((MAX_SIDE, MAX_SIDE))
    buffer = io.BytesIO()
    image.save(buffer, format='JPEG', quality=88, optimize=True)
    return ContentFile(buffer.getvalue())
