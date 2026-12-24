import logging
import smtplib

from django.conf import settings
from django.contrib import admin, messages
from django.core.mail import send_mail
from django.utils import timezone
from unfold.admin import ModelAdmin

from .models import (
    Article,
    BookingRequest,
    ContentBlock,
    GalleryImage,
    Inquiry,
    Service,
    SiteSettings,
)

logger = logging.getLogger(__name__)


@admin.register(SiteSettings)
class SiteSettingsAdmin(ModelAdmin):
    fieldsets = [
        ("Brand and homepage", {"fields": ["brand_name", "tagline", "hero_heading", "hero_copy"]}),
        (
            "Contact details",
            {
                "fields": [
                    "email",
                    "phone",
                    "secondary_phone",
                    "whatsapp_number",
                    "address",
                    "instagram_url",
                    "booking_note",
                ]
            },
        ),
    ]

    def has_add_permission(self, request):
        return not SiteSettings.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(ContentBlock)
class ContentBlockAdmin(ModelAdmin):
    list_display = ["title", "page", "sort_order", "is_published"]
    list_filter = ["page", "is_published"]
    list_editable = ["sort_order", "is_published"]
    search_fields = ["title", "body"]
    ordering = ["page", "sort_order"]


@admin.register(Service)
class ServiceAdmin(ModelAdmin):
    list_display = ["title", "sort_order", "is_published"]
    list_editable = ["sort_order", "is_published"]
    prepopulated_fields = {"slug": ["title"]}
    search_fields = ["title", "summary", "description"]


@admin.register(GalleryImage)
class GalleryImageAdmin(ModelAdmin):
    list_display = ["caption", "category", "event_date", "sort_order", "is_published"]
    list_filter = ["category", "is_published"]
    list_editable = ["sort_order", "is_published"]
    search_fields = ["caption", "category", "alt_text"]


@admin.register(Article)
class ArticleAdmin(ModelAdmin):
    list_display = ["title", "status", "published_at"]
    list_filter = ["status"]
    list_editable = ["status"]
    prepopulated_fields = {"slug": ["title"]}
    search_fields = ["title", "excerpt", "body"]
    date_hierarchy = "published_at"


@admin.action(description="Send selected inquiry replies")
def send_inquiry_replies(modeladmin, request, queryset):
    sent_count = 0
    failed_count = 0
    skipped_count = 0
    for inquiry in queryset:
        if not inquiry.admin_reply.strip():
            skipped_count += 1
            continue
        try:
            send_mail(
                f"Re: your inquiry to {SiteSettings.objects.get_or_create(pk=1)[0].brand_name}",
                inquiry.admin_reply,
                settings.DEFAULT_FROM_EMAIL,
                [inquiry.email],
                fail_silently=False,
            )
        except (OSError, smtplib.SMTPException):
            logger.exception("Could not send inquiry reply for inquiry %s.", inquiry.pk)
            failed_count += 1
            continue
        inquiry.status = "replied"
        inquiry.replied_at = timezone.now()
        inquiry.save(update_fields=["status", "replied_at"])
        sent_count += 1
    if sent_count:
        modeladmin.message_user(request, f"Sent {sent_count} reply/replies.", messages.SUCCESS)
    if skipped_count:
        modeladmin.message_user(
            request,
            f"Skipped {skipped_count} inquiry/inquiries without a reply.",
            messages.WARNING,
        )
    if failed_count:
        modeladmin.message_user(
            request,
            f"Could not send {failed_count} reply/replies. Check the server logs and email settings.",
            messages.ERROR,
        )


@admin.register(Inquiry)
class InquiryAdmin(ModelAdmin):
    list_display = ["name", "event_type", "event_date", "status", "created_at"]
    list_filter = ["status", "event_type", "created_at"]
    list_editable = ["status"]
    search_fields = ["name", "email", "phone", "message"]
    readonly_fields = ["created_at", "replied_at"]
    actions = [send_inquiry_replies]
    fieldsets = [
        (
            "Inquiry",
            {
                "fields": [
                    "name",
                    "email",
                    "phone",
                    "event_type",
                    "event_date",
                    "guest_count",
                    "message",
                    "status",
                    "created_at",
                ]
            },
        ),
        ("Reply", {"fields": ["admin_reply", "replied_at"]}),
    ]


@admin.register(BookingRequest)
class BookingRequestAdmin(ModelAdmin):
    list_display = ["name", "event_type", "event_date", "guest_count", "status", "created_at"]
    list_filter = ["status", "event_type", "event_date"]
    list_editable = ["status"]
    search_fields = ["name", "email", "phone", "venue", "details"]
    readonly_fields = ["created_at"]
