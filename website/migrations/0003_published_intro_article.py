from django.db import migrations
from django.utils import timezone


def ensure_introductory_article(apps, schema_editor):
    # A data migration makes the introductory article available after `migrate`
    # even when the user forgets the optional `seed_website` command.
    BlogPost = apps.get_model("website", "BlogPost")
    BlogPost.objects.using(schema_editor.connection.alias).get_or_create(
        slug="schoolink-academy-tanzania-schools",  # old URL is kept live
        defaults={
            "title": "School Link Academy: School Management for Tanzanian Schools",
            "excerpt": "See how School Link Academy helps with student records, exams, fees, attendance and parent communication.",
            "body": (
                "A school works best when teachers, administrators and parents have the right information. "
                "School Link Academy brings school records, admissions, academics, attendance and fees into a clearer workflow.\n\n"
                "School records in one place\n\n"
                "School offices can discuss student and guardian records, class organisation, staff permissions and reporting.\n\n"
                "Results and parent communication\n\n"
                "Schools can explore exam results, report cards, a parent portal and optional results messaging through WhatsApp. "
                "Bulk SMS is useful for approved school notices and meeting reminders. Both messaging options require provider "
                "configuration, appropriate school approval and respect for families' privacy.\n\n"
                "A practical starting point\n\n"
                "Contact WorldLink Security Systems to book a demonstration, discuss your school's needs and request a quotation."
            ),
            "published": True,
            "published_at": timezone.now(),
        },
    )


class Migration(migrations.Migration):
    dependencies = [("website", "0002_sitesettings_developer_logo_and_more")]
    operations = [migrations.RunPython(ensure_introductory_article, migrations.RunPython.noop)]
