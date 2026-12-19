from django.apps import AppConfig


class CustomerAuthConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = "apps.customer_auth"

    def ready(self):
        from . import schema  # noqa: F401