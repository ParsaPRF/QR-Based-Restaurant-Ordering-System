import datetime

from django.db import migrations, models
from django.db.models import Q


def create_default_settings(apps, schema_editor):
    settings_model = apps.get_model("restaurant_settings", "RestaurantSettings")
    settings_model.objects.get_or_create(
        pk=1,
        defaults={
            "opening_time": datetime.time(9, 0),
            "closing_time": datetime.time(23, 0),
            "orders_enabled": False,
            "timezone": "Asia/Tehran",
        },
    )


class Migration(migrations.Migration):
    initial = True

    dependencies = []

    operations = [
        migrations.CreateModel(
            name="RestaurantSettings",
            fields=[
                (
                    "id",
                    models.PositiveSmallIntegerField(
                        default=1,
                        editable=False,
                        primary_key=True,
                        serialize=False,
                    ),
                ),
                ("opening_time", models.TimeField(default=datetime.time(9, 0))),
                ("closing_time", models.TimeField(default=datetime.time(23, 0))),
                ("orders_enabled", models.BooleanField(default=False)),
                ("timezone", models.CharField(default="Asia/Tehran", max_length=64)),
                ("updated_at", models.DateTimeField(auto_now=True)),
            ],
            options={
                "verbose_name": "Restaurant settings",
                "verbose_name_plural": "Restaurant settings",
            },
        ),
        migrations.AddConstraint(
            model_name="restaurantsettings",
            constraint=models.CheckConstraint(
                condition=Q(id=1),
                name="restaurant_settings_singleton_pk",
            ),
        ),
        migrations.RunPython(create_default_settings, migrations.RunPython.noop),
    ]
