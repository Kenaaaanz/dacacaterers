from django.core import mail
from django.contrib.auth import get_user_model
from django.test import TestCase, override_settings

from .forms import BookingRequestForm, InquiryForm
from .models import BookingRequest, ContentBlock, Inquiry, SiteSettings


@override_settings(
    EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend",
    MANAGER_EMAIL="hello@example.test",
)
class PublicSiteTests(TestCase):
    def test_about_page_shows_admin_managed_story_sections(self):
        response = self.client.get("/about/")

        self.assertEqual(response.status_code, 200)
        for title in ["Our Values", "Why Us", "About Us", "Vision", "Mission", "Philosophy"]:
            with self.subTest(title=title):
                self.assertContains(response, title)
        self.assertTrue(ContentBlock.objects.filter(page="about").exists())

    def test_what_we_do_page_lists_seeded_experiences(self):
        response = self.client.get("/what-we-do/")

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Weddings &amp; celebrations")
        self.assertContains(response, "Corporate occasions")

    def test_booking_request_is_saved_and_notifies_manager(self):
        response = self.client.post(
            "/book/",
            {
                "name": "Amina Wanjiku",
                "email": "amina@example.test",
                "phone": "+254700111222",
                "event_type": "Wedding",
                "event_date": "2027-08-21",
                "guest_count": "120",
                "venue": "Nairobi",
                "details": "An evening reception.",
            },
        )

        self.assertRedirects(response, "/book/")
        booking = BookingRequest.objects.get(email="amina@example.test")
        self.assertEqual(booking.status, "new")
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn("New booking request", mail.outbox[0].subject)

    def test_contact_inquiry_is_saved_and_reply_address_is_set(self):
        response = self.client.post(
            "/contact/",
            {
                "name": "Brian Otieno",
                "email": "brian@example.test",
                "phone": "+254700333444",
                "event_type": "Anniversary",
                "event_date": "",
                "guest_count": "",
                "message": "Could you share your private dining options?",
            },
        )

        self.assertRedirects(response, "/contact/")
        inquiry = Inquiry.objects.get(email="brian@example.test")
        self.assertEqual(inquiry.status, "new")
        self.assertEqual(mail.outbox[0].reply_to, ["brian@example.test"])

    def test_public_forms_show_format_examples_for_every_field(self):
        examples = {
            "name": "Your first and last name",
            "email": "you@example.com",
            "phone": "+254 7XX XXX XXX",
            "event_type": "e.g. wedding, private dinner",
            "event_date": "YYYY-MM-DD",
            "guest_count": "e.g. 120",
            "message": "Tell us a little about what you have in mind",
            "venue": "Venue or town, if known",
            "details": "Share any details that will help us plan",
        }

        for form_class in [InquiryForm, BookingRequestForm]:
            with self.subTest(form=form_class.__name__):
                form = form_class()
                for field_name in form.fields:
                    self.assertTrue(
                        form.fields[field_name].widget.attrs.get("placeholder"),
                        f"{form_class.__name__}.{field_name} needs a placeholder",
                    )

                date_field = form.fields["event_date"]
                self.assertEqual(date_field.help_text, "Format: YYYY-MM-DD (for example, 2027-08-21).")
                for field_name in form.fields:
                    if field_name in examples:
                        self.assertEqual(
                            form.fields[field_name].widget.attrs["placeholder"],
                            examples[field_name],
                        )

        self.assertContains(self.client.get("/contact/"), "YYYY-MM-DD")
        self.assertContains(self.client.get("/book/"), "YYYY-MM-DD")

    def test_booking_rejects_dates_not_matching_the_displayed_format(self):
        response = self.client.post(
            "/book/",
            {
                "name": "Amina Wanjiku",
                "email": "amina@example.test",
                "phone": "+254700111222",
                "event_type": "Wedding",
                "event_date": "21/08/2027",
                "guest_count": "120",
                "venue": "Nairobi",
                "details": "An evening reception.",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn("event_date", response.context["form"].errors)

    def test_homepage_uses_managed_brand_settings(self):
        SiteSettings.objects.filter(pk=1).update(brand_name="Daca House")

        response = self.client.get("/")

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Daca House")

    def test_company_contact_details_are_current(self):
        site = SiteSettings.objects.get(pk=1)

        self.assertEqual(site.email, "dmgichaba@yahoo.com")
        self.assertEqual(site.phone, "+254725828040")
        self.assertEqual(site.secondary_phone, "+254710728721")
        self.assertEqual(site.whatsapp_number, "254725828040")
        self.assertEqual(
            site.address,
            "Solar Plaza 1st Floor, Suite 10 at Daraja Mbili Market "
            "Along Kisii - Kisumu Road",
        )

    def test_admin_dashboard_shows_six_charts_and_status_cards(self):
        admin_user = get_user_model().objects.create_superuser(
            username="dashboard-admin",
            email="admin@example.test",
            password="test-password-for-dashboard",
        )
        self.client.force_login(admin_user)

        response = self.client.get("/admin/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context["daca_dashboard"]["charts"]), 6)
        self.assertEqual(len(response.context["daca_dashboard"]["status_cards"]), 6)
        self.assertContains(response, "Enquiries received")
        self.assertContains(response, "Booking pipeline")
