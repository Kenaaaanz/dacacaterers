import json
from datetime import date, datetime, time

from django.db.models import Count
from django.db.models.functions import TruncMonth
from django.urls import reverse
from django.utils import timezone

from .models import Article, BookingRequest, GalleryImage, Inquiry, Service


MONTH_COUNT = 12
MONTH_LABEL_FORMAT = "%b %y"
WINE = "#64232e"
WINE_LIGHT = "#a76b73"
SILVER = "#aaa6a2"
PEARL = "#e9e3da"
GREEN = "#637d69"
AMBER = "#b88648"


def _month_range():
    current = timezone.localdate().replace(day=1)
    months = []
    for offset in range(MONTH_COUNT - 1, -1, -1):
        month_index = current.month - 1 - offset
        year = current.year + month_index // 12
        month = month_index % 12 + 1
        months.append(date(year, month, 1))
    return months


def _monthly_chart(queryset, date_field, label, color, start):
    month_counts = {
        entry["month"].strftime("%Y-%m"): entry["total"]
        for entry in queryset.filter(**{f"{date_field}__gte": start})
        .annotate(month=TruncMonth(date_field))
        .values("month")
        .annotate(total=Count("pk"))
    }
    return {
        "labels": [month.strftime(MONTH_LABEL_FORMAT) for month in _month_range()],
        "datasets": [
            {
                "label": label,
                "data": [month_counts.get(month.strftime("%Y-%m"), 0) for month in _month_range()],
                "borderColor": color,
                "backgroundColor": color,
                "fill": False,
                "tension": 0.3,
            }
        ],
    }


def _distribution_chart(rows, label, colors):
    return {
        "labels": [row["label"] for row in rows],
        "datasets": [
            {
                "label": label,
                "data": [row["total"] for row in rows],
                "backgroundColor": colors[: len(rows)],
            }
        ],
    }


def _status_rows(model, choices):
    counts = dict(
        model.objects.values("status")
        .annotate(total=Count("pk"))
        .values_list("status", "total")
    )
    return [{"label": label, "total": counts.get(value, 0)} for value, label in choices]


def dashboard_callback(request, context):
    now = timezone.now()
    current_month = timezone.localdate().replace(day=1)
    first_month = _month_range()[0]
    range_start = timezone.make_aware(datetime.combine(first_month, time.min))

    inquiry_status = _status_rows(Inquiry, Inquiry.STATUS_CHOICES)
    booking_status = _status_rows(BookingRequest, BookingRequest.STATUS_CHOICES)
    gallery_categories = list(
        GalleryImage.objects.filter(is_published=True)
        .values("category")
        .annotate(total=Count("pk"))
        .order_by("-total", "category")[:8]
    )
    gallery_rows = [
        {"label": row["category"] or "Uncategorised", "total": row["total"]}
        for row in gallery_categories
    ]

    published_articles = Article.objects.filter(status=Article.PUBLISHED, published_at__lte=now)
    charts = [
        {
            "title": "Enquiries received",
            "description": "Monthly website enquiries over the past year",
            "kind": "line",
            "data": _monthly_chart(
                Inquiry.objects.all(), "created_at", "Enquiries", WINE, range_start
            ),
        },
        {
            "title": "Booking requests",
            "description": "Monthly event booking requests",
            "kind": "line",
            "data": _monthly_chart(
                BookingRequest.objects.all(),
                "created_at",
                "Bookings",
                WINE_LIGHT,
                range_start,
            ),
        },
        {
            "title": "Enquiry pipeline",
            "description": "All enquiries, grouped by response status",
            "kind": "bar",
            "data": _distribution_chart(
                inquiry_status,
                "Enquiries",
                [AMBER, WINE_LIGHT, GREEN, SILVER],
            ),
        },
        {
            "title": "Booking pipeline",
            "description": "Booking requests, grouped by confirmation status",
            "kind": "bar",
            "data": _distribution_chart(
                booking_status,
                "Bookings",
                [AMBER, WINE_LIGHT, GREEN, SILVER],
            ),
        },
        {
            "title": "Gallery collection",
            "description": "Published photographs by event category",
            "kind": "bar",
            "data": _distribution_chart(
                gallery_rows,
                "Photographs",
                [WINE, WINE_LIGHT, SILVER, PEARL, GREEN, AMBER, "#80666a", "#d0b1a7"],
            ),
        },
        {
            "title": "Journal publishing",
            "description": "Published stories by month over the past year",
            "kind": "line",
            "data": _monthly_chart(
                published_articles,
                "published_at",
                "Stories",
                GREEN,
                range_start,
            ),
        },
    ]
    for chart in charts:
        chart["data"] = json.dumps(chart["data"])

    status_cards = [
        {
            "label": "New enquiries",
            "value": Inquiry.objects.filter(status="new").count(),
            "detail": "Awaiting a first reply",
            "icon": "mark_email_unread",
            "href": reverse("admin:catering_inquiry_changelist"),
            "tone": "wine",
        },
        {
            "label": "New booking requests",
            "value": BookingRequest.objects.filter(status="new").count(),
            "detail": "Awaiting a response",
            "icon": "event_note",
            "href": reverse("admin:catering_bookingrequest_changelist"),
            "tone": "amber",
        },
        {
            "label": "Confirmed upcoming events",
            "value": BookingRequest.objects.filter(
                status="confirmed", event_date__gte=timezone.localdate()
            ).count(),
            "detail": "Dates on the calendar",
            "icon": "event_available",
            "href": reverse("admin:catering_bookingrequest_changelist"),
            "tone": "green",
        },
        {
            "label": "Published gallery photos",
            "value": GalleryImage.objects.filter(is_published=True).count(),
            "detail": "Ready for the website",
            "icon": "photo_library",
            "href": reverse("admin:catering_galleryimage_changelist"),
            "tone": "silver",
        },
        {
            "label": "Published journal stories",
            "value": published_articles.count(),
            "detail": "Live magazine articles",
            "icon": "auto_stories",
            "href": reverse("admin:catering_article_changelist"),
            "tone": "wine",
        },
        {
            "label": "Active services",
            "value": Service.objects.filter(is_published=True).count(),
            "detail": "Visible offerings",
            "icon": "restaurant_menu",
            "href": reverse("admin:catering_service_changelist"),
            "tone": "green",
        },
    ]

    context.update(
        {
            "daca_dashboard": {
                "charts": charts,
                "status_cards": status_cards,
                "current_month": current_month,
            }
        }
    )
    return context
