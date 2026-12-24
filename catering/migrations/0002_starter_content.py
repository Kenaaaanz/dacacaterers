from django.db import migrations


ABOUT_BLOCKS = [
    (
        "Our Values",
        "Care in every detail. Warmth in every welcome. We believe great hospitality is generous, thoughtful and made for the people around the table.",
    ),
    (
        "Why Us",
        "We listen first, then bring your ideas to life with considered menus, attentive service and a team that cares about how the whole day feels.",
    ),
    (
        "About Us",
        "Daca Caterers brings people together over good food and gracious hospitality. From the first conversation to the final farewell, we make every occasion feel personal.",
    ),
    (
        "Vision",
        "To be the name people trust to turn a gathering into a memory they will carry with them.",
    ),
    (
        "Mission",
        "To create thoughtful food experiences and welcoming celebrations through care, creativity and exceptional service.",
    ),
    (
        "Philosophy",
        "The best occasions are never only about what is on the plate. They are about how people feel, the stories they share and the care behind every detail.",
    ),
]

SERVICES = [
    (
        "Weddings & celebrations",
        "weddings-celebrations",
        "Considered menus and gracious hospitality for the days you will remember forever.",
        "From intimate ceremonies to joyful receptions, we work with you to bring the feeling and flavour of your day to life.",
    ),
    (
        "Private dining",
        "private-dining",
        "An intimate table, a thoughtful menu, and the pleasure of being looked after.",
        "At home or in a setting chosen just for you, we create an inviting dining experience for your favourite people.",
    ),
    (
        "Corporate occasions",
        "corporate-occasions",
        "Polished, generous hospitality that makes doing business a pleasure.",
        "From executive dinners to company celebrations, our team brings care, confidence and a welcoming touch.",
    ),
    (
        "Special gatherings",
        "special-gatherings",
        "A little extra care for all the moments in between.",
        "Birthdays, anniversaries and just-because afternoons deserve something lovely, too.",
    ),
]


def create_starter_content(apps, schema_editor):
    SiteSettings = apps.get_model("catering", "SiteSettings")
    ContentBlock = apps.get_model("catering", "ContentBlock")
    Service = apps.get_model("catering", "Service")

    SiteSettings.objects.get_or_create(
        pk=1,
        defaults={
            "brand_name": "Daca Caterers",
            "tagline": "The art of bringing people together.",
            "hero_heading": "Gather beautifully.",
            "hero_copy": (
                "Thoughtful food, gracious service, and unforgettable celebrations. "
                "We make every occasion feel entirely your own."
            ),
            "email": "hello@dacacaterers.co.ke",
            "phone": "+254 700 000 000",
            "whatsapp_number": "254700000000",
        },
    )
    for order, (title, body) in enumerate(ABOUT_BLOCKS):
        ContentBlock.objects.get_or_create(
            page="about",
            title=title,
            defaults={"body": body, "sort_order": order, "is_published": True},
        )
    ContentBlock.objects.get_or_create(
        page="what-we-do",
        title="The Daca experience",
        defaults={
            "body": (
                "From the first idea to the last toast, we bring thoughtful food and "
                "warm, attentive service to the occasions that matter to you."
            ),
            "sort_order": 0,
            "is_published": True,
        },
    )
    for order, (title, slug, summary, description) in enumerate(SERVICES):
        Service.objects.get_or_create(
            slug=slug,
            defaults={
                "title": title,
                "summary": summary,
                "description": description,
                "sort_order": order,
                "is_published": True,
            },
        )


class Migration(migrations.Migration):
    dependencies = [("catering", "0001_initial")]

    operations = [migrations.RunPython(create_starter_content, migrations.RunPython.noop)]
