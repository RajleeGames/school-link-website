from django.db import models
from django.core.validators import FileExtensionValidator
from django.urls import reverse
from django.utils import timezone


class Timestamped(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class SiteSettings(models.Model):
    site_name = models.CharField(max_length=100, default="School Link Academy")
    contact_email = models.EmailField(default="info@worldlinksecurity.co.tz")
    phone_primary = models.CharField(max_length=24, default="+255780850748", help_text="Primary WorldLink contact number shown in the header and footer.")
    phone_secondary = models.CharField(max_length=24, default="+255761989473", help_text="Second WorldLink contact number shown in the footer.")
    developer_name = models.CharField(max_length=140, default="WORLD LINK SECURITY SYSTEMS")
    hero_badge = models.CharField(max_length=130, default="MADE FOR TANZANIA'S SCHOOLS")
    seo_description = models.CharField(max_length=260, default="School Link Academy is a school management system developed by WorldLink Security Systems for Tanzania.")
    portal_url = models.URLField(blank=True, help_text="Leave blank until the separate school application is deployed.")
    school_logo = models.FileField(upload_to="branding/school/", blank=True, validators=[FileExtensionValidator(["png", "jpg", "jpeg", "webp"])], help_text="Optional square PNG/JPG/WebP logo. The supplied School Link Academy crest is used until you upload one.")
    developer_logo = models.FileField(upload_to="branding/worldlink/", blank=True, validators=[FileExtensionValidator(["png", "jpg", "jpeg", "webp"])], help_text="Optional WorldLink logo. The supplied WorldLink icon is shown by default.")
    facebook_url = models.URLField(blank=True, help_text="Optional official Facebook page URL; empty links will not be displayed.")
    instagram_url = models.URLField(blank=True)
    tiktok_url = models.URLField(blank=True)
    youtube_url = models.URLField(blank=True)
    twitter_url = models.URLField(blank=True, help_text="Official X (formerly Twitter) profile URL.")
    linkedin_url = models.URLField(blank=True)

    class Meta:
        verbose_name = "Website settings"
        verbose_name_plural = "Website settings"

    def __str__(self):
        return self.site_name

    def save(self, *args, **kwargs):
        self.pk = 1
        super().save(*args, **kwargs)


class Feature(Timestamped):
    CATEGORY_CHOICES = [
        ("academics", "Academics"), ("finance", "Finance"),
        ("administration", "Administration"), ("operations", "Operations"),
    ]
    title = models.CharField(max_length=110)
    slug = models.SlugField(unique=True)
    description = models.TextField(max_length=500)
    highlights = models.TextField(blank=True, help_text="One highlight per line.")
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, default="administration")
    sort_order = models.PositiveSmallIntegerField(default=0)
    is_active = models.BooleanField(default=True)
    is_featured = models.BooleanField(default=False)

    class Meta:
        ordering = ["sort_order", "title"]

    def __str__(self):
        return self.title

    @property
    def highlight_list(self):
        return [line.strip() for line in self.highlights.splitlines() if line.strip()]


class PricingPlan(Timestamped):
    name = models.CharField(max_length=95)
    slug = models.SlugField(unique=True)
    tagline = models.CharField(max_length=190)
    monthly_price = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True, help_text="Leave empty to show 'Request quotation'.")
    annual_price = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    benefits = models.TextField(help_text="One benefit per line.")
    is_active = models.BooleanField(default=True)
    is_featured = models.BooleanField(default=False)
    sort_order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["sort_order", "name"]

    def __str__(self):
        return self.name

    @property
    def benefit_list(self):
        return [line.strip() for line in self.benefits.splitlines() if line.strip()]


class FAQ(Timestamped):
    question = models.CharField(max_length=220)
    answer = models.TextField()
    sort_order = models.PositiveSmallIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["sort_order", "pk"]
        verbose_name = "Frequently asked question"

    def __str__(self):
        return self.question


class BlogPost(Timestamped):
    title = models.CharField(max_length=180)
    slug = models.SlugField(unique=True)
    excerpt = models.CharField(max_length=260)
    body = models.TextField(help_text="Plain text with paragraphs. HTML is not rendered.")
    published = models.BooleanField(default=False)
    published_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-published_at", "-created_at"]

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse("blog_post", kwargs={"slug": self.slug})

    def save(self, *args, **kwargs):
        if self.published and not self.published_at:
            self.published_at = timezone.now()
        super().save(*args, **kwargs)


class DemoEnquiry(models.Model):
    TYPES = [
        ("demo", "Book a demo"), ("pricing", "Request pricing"),
        ("onboarding", "School onboarding"), ("general", "General enquiry"),
    ]
    STATUS = [("new", "New"), ("contacted", "Contacted"), ("qualified", "Qualified"), ("closed", "Closed")]
    full_name = models.CharField(max_length=120)
    school_name = models.CharField(max_length=160)
    email = models.EmailField(max_length=160)
    phone = models.CharField(max_length=28, blank=True)
    inquiry_type = models.CharField(max_length=20, choices=TYPES, default="demo")
    message = models.TextField(max_length=1800, blank=True)
    status = models.CharField(max_length=20, choices=STATUS, default="new")
    internal_notes = models.TextField(blank=True, help_text="Private WorldLink team notes. Never shown publicly.")
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name_plural = "Demo enquiries"

    def __str__(self):
        return f"{self.school_name} — {self.full_name}"


# Editorial photography is managed independently of school records and branding.
PHOTO_SLOTS = [('home_security', 'Home — security and trust'), ('home_school_office', 'Home — school office'), ('home_family', 'Home — families'), ('parent_mobile', 'Parent communication — family phone'), ('parent_team', 'Parent communication — school team'), ('contact_team', 'Contact — team'), ('features_team', 'Features — school team'), ('about_team', 'About — school team'), ('solutions_family', 'Solutions — parent communication'), ('onboarding_team', 'How it works — onboarding'), ('cta_home', 'Home — closing banner'), ('cta_parent_communication', 'Parent communication — closing banner'), ('cta_features', 'Features — closing banner'), ('cta_solutions', 'Solutions — closing banner'), ('cta_pricing', 'Pricing — closing banner'), ('cta_about', 'About — closing banner'), ('cta_blog', 'Insights — closing banner'), ('cta_how_it_works', 'How it works — closing banner')]


def validate_photo_size(value):
    from django.core.exceptions import ValidationError
    if value.size > 8 * 1024 * 1024:
        raise ValidationError("Upload a photograph no larger than 8 MB.")


class WebsitePhoto(Timestamped):
    FIT_CHOICES = [("contain", "Show entire image (recommended)"), ("cover", "Fill frame (may crop)")]
    POSITION_CHOICES = [("center", "Centre"), ("top", "Top"), ("bottom", "Bottom"), ("left", "Left"), ("right", "Right")]
    slot = models.CharField(max_length=48, unique=True, choices=PHOTO_SLOTS)
    image = models.ImageField(upload_to="website/photos/%Y/%m/", blank=True, validators=[FileExtensionValidator(["jpg", "jpeg", "png", "webp"]), validate_photo_size], help_text="JPEG, PNG or WebP, up to 8 MB. Recommended: landscape 1600 × 900. Leave empty to hide the image.")
    alt_text = models.CharField(max_length=200, blank=True, help_text="Briefly describe the picture for accessibility. Required when uploading a photo.")
    fit = models.CharField(max_length=10, choices=FIT_CHOICES, default="contain")
    position = models.CharField(max_length=10, choices=POSITION_CHOICES, default="center")

    class Meta:
        ordering = ["slot"]
        verbose_name = "Website image"
        verbose_name_plural = "Website images"

    def __str__(self):
        return self.get_slot_display()
