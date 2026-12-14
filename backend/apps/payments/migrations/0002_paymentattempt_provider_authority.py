from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ('payments', '0001_initial'),
    ]

    operations = [
        migrations.AddField(
            model_name='paymentattempt',
            name='provider_authority',
            field=models.CharField(blank=True, default=None, max_length=128, null=True, unique=True),
        ),
    ]
