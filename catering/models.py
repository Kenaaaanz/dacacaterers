from django.db import models
from django.utils import timezone
from django.utils.text import slugify


class SiteSettings(models.Model):
    brand_name = models.CharField(max_length=100, default="Daca Caterers")
    tagline = models.CharField(
        max_length=180,
        default="The art of bringing people together.",
    )
    hero_heading = models.CharField(
        max_length=180,
        default="Gather beautifully.",
    )
    hero_copy = models.TextField(
        default="Thoughtful food, gracious service, and unforgettable celebrations. "
        "We make every occasion feel entirely your own.",
    )
    email = models.EmailField(default="dmgichaba@yahoo.com")
    phone = models.CharField(max_length=40, default="+254725828040")
    secondary_phone = models.CharField(max_length=40, default="+254710728721")
    whatsapp_number = models.CharField(
        max_length=24,
        default="254725828040",
        help_text="International format, digits only (for example 254700000000).",
    )
    address = models.CharField(
        max_length=240,
        default="Solar Plaza 1st Floor, Suite 10 at Daraja Mbili Market Along Kisii - Kisumu Road",
    )
    instagram_url = models.URLField(blank=True)
    booking_note = models.CharField(
        max_length=240,
        default="Tell us what you are celebrating. We will be in touch within one working day.",
    )
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "site settings"
        verbose_name_plural = "site settings"

    def __str__(self):
        return "Website settings"


class ContentBlock(models.Model):
    PAGE_CHOICES = [
        ("about", "About us"),
        ("what-we-do", "What we do"),
    ]

    page = models.CharField(max_length=20, choices=PAGE_CHOICES)
    title = models.CharField(max_length=120)
    body = models.TextField()
    image = models.ImageField(upload_to="content/", blank=True)
    sort_order = models.PositiveSmallIntegerField(default=0)
    is_published = models.BooleanField(default=True)

    class Meta:
        ordering = ["sort_order", "id"]

    def __str__(self):
        return f"{self.get_page_display()}: {self.title}"


class Service(models.Model):
    title = models.CharField(max_length=120)
    slug = models.SlugField(max_length=140, unique=True, blank=True)
    summary = models.CharField(max_length=240)
    description = models.TextField(blank=True)
    image = models.ImageField(upload_to="services/", blank=True)
    sort_order = models.PositiveSmallIntegerField(default=0)
    is_published = models.BooleanField(default=True)

    class Meta:
        ordering = ["sort_order", "title"]

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.title


class GalleryImage(models.Model):
    image = models.ImageField(upload_to="gallery/")
    caption = models.CharField(max_length=180, blank=True)
    category = models.CharField(max_length=80, blank=True)
    alt_text = models.CharField(max_length=180, blank=True)
    event_date = models.DateField(null=True, blank=True)
    sort_order = models.PositiveSmallIntegerField(default=0)
    is_published = models.BooleanField(default=True)

    class Meta:
        ordering = ["sort_order", "-event_date", "-id"]
        verbose_name = "gallery photograph"
        verbose_name_plural = "gallery photographs"

    def __str__(self):
        return self.caption or f"Gallery photograph {self.pk or ''}"


class Article(models.Model):
    DRAFT = "draft"
    PUBLISHED = "published"
    STATUS_CHOICES = [(DRAFT, "Draft"), (PUBLISHED, "Published")]

    title = models.CharField(max_length=180)
    slug = models.SlugField(max_length=200, unique=True, blank=True)
    excerpt = models.CharField(max_length=300)
    body = models.TextField()
    cover_image = models.ImageField(upload_to="journal/", blank=True)
    status = models.CharField(max_length=12, choices=STATUS_CHOICES, default=DRAFT)
    published_at = models.DateTimeField(default=timezone.now)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-published_at", "-id"]

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.title


class Inquiry(models.Model):
    STATUS_CHOICES = [
        ("new", "New"),
        ("in_progress", "In progress"),
        ("replied", "Replied"),
        ("closed", "Closed"),
    ]

    name = models.CharField(max_length=120)
    email = models.EmailField()
    phone = models.CharField(max_length=40, blank=True)
    event_type = models.CharField(max_length=120, blank=True)
    event_date = models.DateField(null=True, blank=True)
    guest_count = models.PositiveIntegerField(null=True, blank=True)
    message = models.TextField()
    status = models.CharField(max_length=16, choices=STATUS_CHOICES, default="new")
    admin_reply = models.TextField(blank=True)
    replied_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.name} — {self.event_type or 'General inquiry'}"


class BookingRequest(models.Model):
    STATUS_CHOICES = [
        ("new", "New"),
        ("contacted", "Contacted"),
        ("confirmed", "Confirmed"),
        ("declined", "Declined"),
    ]

    name = models.CharField(max_length=120)
    email = models.EmailField()
    phone = models.CharField(max_length=40)
    event_type = models.CharField(max_length=120)
    event_date = models.DateField()
    guest_count = models.PositiveIntegerField()
    venue = models.CharField(max_length=180, blank=True)
    details = models.TextField(blank=True)
    status = models.CharField(max_length=16, choices=STATUS_CHOICES, default="new")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "booking request"
        verbose_name_plural = "booking requests"

    def __str__(self):
        return f"{self.event_type} for {self.name} on {self.event_date}"
