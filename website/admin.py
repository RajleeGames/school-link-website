from django.contrib import admin
from .models import BlogPost, DemoEnquiry, FAQ, Feature, PricingPlan, SiteSettings

admin.site.site_header = "School Link Academy · Website Control"
admin.site.site_title = "School Link Website Control"
admin.site.index_title = "Website content and enquiries"


@admin.register(SiteSettings)
class SiteSettingsAdmin(admin.ModelAdmin):
    list_display = ("site_name", "contact_email", "portal_url")
    fieldsets = (
        ("School Link Academy", {"fields": ("site_name", "school_logo", "hero_badge", "seo_description", "portal_url")}),
        ("WorldLink developer details", {"fields": ("developer_name", "developer_logo", "contact_email", "phone_primary", "phone_secondary")}),
        ("Official social media", {"fields": ("facebook_url", "instagram_url", "tiktok_url", "youtube_url", "twitter_url", "linkedin_url"), "description": "Use official profile URLs when known; public fallback links open searches, not unverified accounts."}),
    )

    def has_add_permission(self, request):
        return not SiteSettings.objects.exists() and super().has_add_permission(request)

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(Feature)
class FeatureAdmin(admin.ModelAdmin):
    list_display = ("title", "category", "sort_order", "is_featured", "is_active")
    list_editable = ("sort_order", "is_featured", "is_active")
    list_filter = ("category", "is_active", "is_featured")
    search_fields = ("title", "description")
    prepopulated_fields = {"slug": ("title",)}


@admin.register(PricingPlan)
class PricingPlanAdmin(admin.ModelAdmin):
    list_display = ("name", "monthly_price", "annual_price", "sort_order", "is_featured", "is_active")
    list_editable = ("sort_order", "is_featured", "is_active")
    prepopulated_fields = {"slug": ("name",)}


@admin.register(FAQ)
class FAQAdmin(admin.ModelAdmin):
    list_display = ("question", "sort_order", "is_active")
    list_editable = ("sort_order", "is_active")
    search_fields = ("question", "answer")


@admin.register(BlogPost)
class BlogPostAdmin(admin.ModelAdmin):
    list_display = ("title", "published", "published_at", "updated_at")
    list_filter = ("published",)
    search_fields = ("title", "body")
    prepopulated_fields = {"slug": ("title",)}


@admin.register(DemoEnquiry)
class DemoEnquiryAdmin(admin.ModelAdmin):
    list_display = ("school_name", "full_name", "email", "inquiry_type", "status", "created_at")
    list_filter = ("status", "inquiry_type", "created_at")
    list_editable = ("status",)
    search_fields = ("school_name", "full_name", "email", "phone")
    readonly_fields = ("full_name", "school_name", "email", "phone", "inquiry_type", "message", "created_at")

    def has_add_permission(self, request):
        return False


from django import forms
from django.utils.html import format_html
from .models import WebsitePhoto


class WebsitePhotoForm(forms.ModelForm):
    class Meta:
        model = WebsitePhoto
        fields = ("image", "alt_text", "fit", "position")

    def clean_image(self):
        image = self.cleaned_data.get("image")
        # Django ImageField verifies the content. Restrict the actual format too.
        if image and hasattr(image, "image"):
            if image.image.format not in {"JPEG", "PNG", "WEBP"}:
                raise forms.ValidationError("Only genuine JPEG, PNG and WebP images are supported.")
            if image.image.width * image.image.height > 24_000_000:
                raise forms.ValidationError("Image dimensions are too large (maximum 24 megapixels).")
        return image

    def clean(self):
        data = super().clean()
        if data.get("image") and not (data.get("alt_text") or "").strip():
            self.add_error("alt_text", "Describe the uploaded picture.")
        return data


@admin.register(WebsitePhoto)
class WebsitePhotoAdmin(admin.ModelAdmin):
    form = WebsitePhotoForm
    list_display = ("section", "preview", "fit", "position", "updated_at")
    list_filter = ("fit", "position")
    search_fields = ("slot", "alt_text")
    readonly_fields = ("section", "preview")
    fields = ("section", "preview", "image", "alt_text", "fit", "position")

    @admin.display(description="Website section", ordering="slot")
    def section(self, obj):
        return obj.get_slot_display()

    @admin.display(description="Current image")
    def preview(self, obj):
        if obj.image:
            return format_html('<img src="{}" alt="" style="max-width:160px;max-height:90px;object-fit:contain">', obj.image.url)
        return "No image — section uses its clean text layout"

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
