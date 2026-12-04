from django.db import migrations


def update_old_default_brand(apps, schema_editor):
    SiteSettings = apps.get_model("website", "SiteSettings")
    SiteSettings.objects.using(schema_editor.connection.alias).filter(
        site_name="Schoolink Academy"
    ).update(site_name="School Link Academy")
    SiteSettings.objects.using(schema_editor.connection.alias).filter(
        seo_description="Schoolink Academy is a school management system developed by WorldLink Security Systems for Tanzania."
    ).update(seo_description="School Link Academy is a school management system developed by WorldLink Security Systems for Tanzania.")


class Migration(migrations.Migration):
    dependencies = [("website", "0003_published_intro_article")]
    operations = [migrations.RunPython(update_old_default_brand, migrations.RunPython.noop)]
