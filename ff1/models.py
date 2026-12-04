from django.conf import settings
from django.db import models
from django.core.exceptions import ValidationError
from django.core.validators import FileExtensionValidator
import zlib


MAX_PROFILE_IMAGE_BYTES = 5 * 1024 * 1024
MAX_PROFILE_IMAGE_DIMENSION = 4096


def _png_dimensions(data):
    signature = b"\x89PNG\r\n\x1a\n"
    if not data.startswith(signature):
        return None

    offset = len(signature)
    width = height = None
    saw_idat = False
    chunk_count = 0
    while offset < len(data):
        if offset + 12 > len(data):
            raise ValidationError("Upload a complete PNG image.")
        chunk_length = int.from_bytes(data[offset:offset + 4], "big")
        chunk_type = data[offset + 4:offset + 8]
        chunk_end = offset + 12 + chunk_length
        if chunk_end > len(data):
            raise ValidationError("Upload a complete PNG image.")

        checksum_data = data[offset + 4:offset + 8 + chunk_length]
        actual_crc = zlib.crc32(checksum_data) & 0xFFFFFFFF
        expected_crc = int.from_bytes(data[offset + 8 + chunk_length:chunk_end], "big")
        if actual_crc != expected_crc:
            raise ValidationError("The PNG image is damaged. Try exporting it again.")

        if chunk_count == 0:
            if chunk_type != b"IHDR" or chunk_length != 13:
                raise ValidationError("Upload a valid PNG image.")
            width = int.from_bytes(data[offset + 8:offset + 12], "big")
            height = int.from_bytes(data[offset + 12:offset + 16], "big")
        elif chunk_type == b"IDAT":
            saw_idat = True
        elif chunk_type == b"IEND":
            if chunk_length != 0 or not saw_idat or chunk_end != len(data):
                raise ValidationError("Upload a complete PNG image.")
            return width, height
        elif chunk_type[:1].isupper() and chunk_type not in {b"PLTE"}:
            raise ValidationError("This PNG uses an unsupported image format.")

        offset = chunk_end
        chunk_count += 1

    raise ValidationError("Upload a complete PNG image.")


def _jpeg_dimensions(data):
    if not data.startswith(b"\xff\xd8"):
        return None

    start_of_frame = {0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF}
    width = height = None
    offset = 2
    while offset < len(data):
        if data[offset] != 0xFF:
            raise ValidationError("Upload a valid JPG image.")
        while offset < len(data) and data[offset] == 0xFF:
            offset += 1
        if offset >= len(data):
            break
        marker = data[offset]
        offset += 1

        if marker == 0xDA:  # Start of compressed image data.
            if offset + 2 > len(data):
                raise ValidationError("Upload a complete JPG image.")
            scan_length = int.from_bytes(data[offset:offset + 2], "big")
            if scan_length < 2 or offset + scan_length > len(data):
                raise ValidationError("Upload a complete JPG image.")
            if width is None or height is None or not data.endswith(b"\xff\xd9"):
                raise ValidationError("Upload a complete JPG image.")
            return width, height
        if marker in {0xD8, 0xD9, 0x01, *range(0xD0, 0xD8)}:
            continue
        if offset + 2 > len(data):
            break
        segment_length = int.from_bytes(data[offset:offset + 2], "big")
        segment_end = offset + segment_length
        if segment_length < 2 or segment_end > len(data):
            break
        if marker in start_of_frame:
            if segment_length < 7:
                raise ValidationError("Upload a valid JPG image.")
            height = int.from_bytes(data[offset + 3:offset + 5], "big")
            width = int.from_bytes(data[offset + 5:offset + 7], "big")
        offset = segment_end

    raise ValidationError("Upload a complete JPG image.")


def validate_profile_photo(image):
    """Validate JPG/PNG signatures and dimensions using only Python's stdlib."""
    if image.size > MAX_PROFILE_IMAGE_BYTES:
        raise ValidationError("Profile photos must be 5 MB or smaller.")

    try:
        image.seek(0)
        data = image.read(MAX_PROFILE_IMAGE_BYTES + 1)
        if len(data) > MAX_PROFILE_IMAGE_BYTES:
            raise ValidationError("Profile photos must be 5 MB or smaller.")
        dimensions = _png_dimensions(data)
        if dimensions is None:
            dimensions = _jpeg_dimensions(data)
        extension = image.name.rsplit(".", 1)[-1].lower() if "." in image.name else ""
        if dimensions is None or extension not in {"jpg", "jpeg", "png"}:
            raise ValidationError("Use a valid JPG or PNG image.")
        width, height = dimensions
        expected_extensions = {"png"} if data.startswith(b"\x89PNG\r\n\x1a\n") else {"jpg", "jpeg"}
        if extension not in expected_extensions:
            raise ValidationError("The file extension does not match the image content.")
        if not width or not height or width > MAX_PROFILE_IMAGE_DIMENSION or height > MAX_PROFILE_IMAGE_DIMENSION:
            raise ValidationError("Image dimensions must be 4096 × 4096 pixels or smaller.")
    except ValidationError:
        raise
    except Exception as exc:
        raise ValidationError("Upload a valid JPG or PNG image.") from exc
    finally:
        image.seek(0)


class UserProfile(models.Model):
    """Optional profile details owned by one authenticated FormulaDays user."""
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="profile")
    photo = models.FileField(
        upload_to="profile_photos/",
        blank=True,
        validators=[FileExtensionValidator(["jpg", "jpeg", "png"]), validate_profile_photo],
        help_text="JPG or PNG; maximum 5 MB and 4096 × 4096 pixels.",
    )
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.user.username}'s profile"


class KartingBooking(models.Model):
    """A go-kart session booked by a FormulaDays user."""
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="karting_bookings")
    name = models.CharField(max_length=100)
    email = models.EmailField()
    location = models.CharField(max_length=150, help_text="Go-kart track or nearby area")
    booking_date = models.DateField()
    booking_time = models.TimeField()
    participants = models.PositiveSmallIntegerField(default=1)
    duration_minutes = models.PositiveSmallIntegerField(default=20, choices=[(10, "10 minutes"), (20, "20 minutes"), (30, "30 minutes")])
    notes = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=[("Pending", "Pending"), ("Confirmed", "Confirmed"), ("Cancelled", "Cancelled")], default="Pending")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["booking_date", "booking_time"]

    def __str__(self):
        return f"{self.name} - {self.location} ({self.booking_date})"


class TShirtOrder(models.Model):
    """An order for an F1 team T-shirt. This demo records orders; it does not process payments."""
    TEAM_CHOICES = [
        ("Ferrari", "Scuderia Ferrari"),
        ("McLaren", "McLaren F1 Team"),
        ("Mercedes", "Mercedes-AMG PETRONAS"),
        ("Red Bull Racing", "Oracle Red Bull Racing"),
        ("Aston Martin", "Aston Martin Aramco"),
    ]
    SIZE_CHOICES = [("S", "Small (S)"), ("M", "Medium (M)"), ("L", "Large (L)"), ("XL", "Extra Large (XL)")]
    STATUS_CHOICES = [("Placed", "Placed"), ("Processing", "Processing"), ("Shipped", "Shipped"), ("Delivered", "Delivered"), ("Cancelled", "Cancelled")]

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="tshirt_orders")
    team = models.CharField(max_length=30, choices=TEAM_CHOICES)
    size = models.CharField(max_length=2, choices=SIZE_CHOICES)
    quantity = models.PositiveSmallIntegerField(default=1)
    unit_price = models.DecimalField(max_digits=8, decimal_places=2, default=35.00)
    delivery_address = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="Placed")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    @property
    def total_price(self):
        return self.unit_price * self.quantity

    def __str__(self):
        return f"{self.team} T-shirt x{self.quantity} - {self.user}"
