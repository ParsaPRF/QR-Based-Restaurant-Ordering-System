from datetime import timedelta

from django.conf import settings
from django.db import migrations, models
from django.utils import timezone


def set_existing_qr_expiry(apps, schema_editor):
    RestaurantTable = apps.get_model("tables", "RestaurantTable")
    ttl_seconds = getattr(settings, "TABLE_QR_TOKEN_TTL_SECONDS", 2592000)
    expires_at = timezone.now() + timedelta(seconds=ttl_seconds)
    RestaurantTable.objects.using(schema_editor.connection.alias).filter(
        qr_token_digest__isnull=False,
    ).update(qr_token_expires_at=expires_at)


def clear_qr_expiry(apps, schema_editor):
    RestaurantTable = apps.get_model("tables", "RestaurantTable")
    RestaurantTable.objects.using(schema_editor.connection.alias).update(
        qr_token_expires_at=None,
    )


class Migration(migrations.Migration):
    dependencies = [
        ("tables", "0001_initial"),
    ]

    operations = [
        migrations.AddField(
            model_name="restauranttable",
            name="qr_token_expires_at",
            field=models.DateTimeField(blank=True, null=True),
        ),
        migrations.RunPython(set_existing_qr_expiry, clear_qr_expiry),
    ]
