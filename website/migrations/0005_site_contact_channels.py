from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("website", "0004_rename_legacy_brand"),
    ]

    operations = [
        migrations.AddField(
            model_name="sitesettings",
            name="phone_primary",
            field=models.CharField(default="+255780850748", help_text="Primary WorldLink contact number shown in the header and footer.", max_length=24),
        ),
        migrations.AddField(
            model_name="sitesettings",
            name="phone_secondary",
            field=models.CharField(default="+255761989473", help_text="Second WorldLink contact number shown in the footer.", max_length=24),
        ),
        migrations.AddField(
            model_name="sitesettings",
            name="twitter_url",
            field=models.URLField(blank=True, help_text="Official X (formerly Twitter) profile URL."),
        ),
    ]
