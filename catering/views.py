import logging
import smtplib

from django.conf import settings
from django.contrib import messages
from django.core.mail import EmailMessage
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from .forms import BookingRequestForm, InquiryForm
from .models import Article, ContentBlock, GalleryImage, Service

logger = logging.getLogger(__name__)


def _notify_manager(subject, body, reply_to=None):
    try:
        email = EmailMessage(
            subject=subject,
            body=body,
            from_email=settings.DEFAULT_FROM_EMAIL,
            to=[settings.MANAGER_EMAIL],
            reply_to=[reply_to] if reply_to else None,
        )
        return email.send(fail_silently=False) > 0
    except (OSError, smtplib.SMTPException):
        logger.exception("Could not send website notification email.")
        return False


def home(request):
    return render(
        request,
        "catering/home.html",
        {
            "services": Service.objects.filter(is_published=True)[:3],
            "gallery": GalleryImage.objects.filter(is_published=True)[:4],
            "articles": Article.objects.filter(status=Article.PUBLISHED)[:3],
        },
    )


def about(request):
    blocks = ContentBlock.objects.filter(page="about", is_published=True)
    return render(request, "catering/about.html", {"blocks": blocks})


def what_we_do(request):
    blocks = ContentBlock.objects.filter(page="what-we-do", is_published=True)
    services = Service.objects.filter(is_published=True)
    return render(
        request,
        "catering/services.html",
        {"blocks": blocks, "services": services},
    )


def gallery(request):
    photos = GalleryImage.objects.filter(is_published=True)
    categories = photos.exclude(category="").values_list("category", flat=True).distinct()
    return render(
        request,
        "catering/gallery.html",
        {"photos": photos, "categories": categories},
    )


def journal(request):
    articles = Article.objects.filter(status=Article.PUBLISHED, published_at__lte=timezone.now())
    return render(request, "catering/journal.html", {"articles": articles})


def article_detail(request, slug):
    article = get_object_or_404(
        Article,
        slug=slug,
        status=Article.PUBLISHED,
        published_at__lte=timezone.now(),
    )
    return render(request, "catering/article_detail.html", {"article": article})


def contact(request):
    if request.method == "POST":
        form = InquiryForm(request.POST)
        if form.is_valid():
            inquiry = form.save()
            sent = _notify_manager(
                f"New website inquiry from {inquiry.name}",
                (
                    f"Name: {inquiry.name}\nEmail: {inquiry.email}\nPhone: {inquiry.phone}\n"
                    f"Event: {inquiry.event_type}\nDate: {inquiry.event_date or 'Not specified'}\n"
                    f"Guests: {inquiry.guest_count or 'Not specified'}\n\n{inquiry.message}"
                ),
                reply_to=inquiry.email,
            )
            messages.success(request, "Thank you. Your inquiry has been received.")
            if not sent:
                messages.warning(
                    request,
                    "Your inquiry was saved, but our email notification could not be sent. "
                    "Please contact us directly.",
                )
            return redirect("contact")
    else:
        form = InquiryForm()
    return render(request, "catering/contact.html", {"form": form})


def booking(request):
    if request.method == "POST":
        form = BookingRequestForm(request.POST)
        if form.is_valid():
            booking_request = form.save()
            sent = _notify_manager(
                f"New booking request from {booking_request.name}",
                (
                    f"Name: {booking_request.name}\nEmail: {booking_request.email}\n"
                    f"Phone: {booking_request.phone}\nEvent: {booking_request.event_type}\n"
                    f"Date: {booking_request.event_date}\nGuests: {booking_request.guest_count}\n"
                    f"Venue: {booking_request.venue or 'Not specified'}\n\n{booking_request.details}"
                ),
                reply_to=booking_request.email,
            )
            messages.success(
                request,
                "Your booking request is with us. Our team will be in touch to confirm availability.",
            )
            if not sent:
                messages.warning(
                    request,
                    "Your request was saved, but our email notification could not be sent. "
                    "Please contact us directly.",
                )
            return redirect("booking")
    else:
        form = BookingRequestForm()
    return render(request, "catering/booking.html", {"form": form})
