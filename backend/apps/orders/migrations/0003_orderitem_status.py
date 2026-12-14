from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ('orders', '0002_order_checkout_fingerprint_order_idempotency_key_and_more'),
    ]

    operations = [
        migrations.AddField(
            model_name='orderitem',
            name='status',
            field=models.CharField(
                choices=[
                    ('QUEUED', 'Queued'),
                    ('IN_PREPARATION', 'In preparation'),
                    ('READY', 'Ready'),
                ],
                default='QUEUED',
                max_length=20,
            ),
        ),
    ]
