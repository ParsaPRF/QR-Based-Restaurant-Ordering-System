from django.core.management.base import BaseCommand

from apps.restaurant_settings.models import RestaurantSettings


DEMO_PROFILE = {
    "restaurant_name": "GAIA ROOTS",
    "tagline": "Rooted in nature. Made to nourish.",
    "description": (
        "GAIA ROOTS is a plant-forward kitchen inspired by nature, "
        "crafted for curious minds and conscious appetites. "
        "We bring together fresh ingredients, bold flavors, and "
        "creative cooking to make every plate a new experience."
    ),
    "about_us": (
        "At GAIA ROOTS, we believe food is more than something we eat — "
        "it's a connection to nature, creativity, and the world around us.\n\n"
        "Our kitchen explores the beauty of plant-based ingredients, "
        "combining earthy flavors, seasonal inspiration, and "
        "unexpected textures.\n\n"
        "We create food for people who appreciate bold ideas, "
        "thoughtful choices, and experiences beyond the ordinary.\n\n"
        "Stay curious. Eat consciously. Stay rooted."
    ),
    "address": "Demo Location, Green District, Tehran, Iran",
    "phone": "+98 000 000 0000",
    "email": "hello@gaiaroots.example",
}


class Command(BaseCommand):
    help = "Seed the GAIA ROOTS public restaurant profile."

    def add_arguments(self, parser):
        parser.add_argument(
            "--force",
            action="store_true",
            help="Overwrite existing profile text and contact values.",
        )

    def handle(self, *args, **options):
        restaurant = RestaurantSettings.get_solo()
        changed_fields = []

        for field, value in DEMO_PROFILE.items():
            current_value = getattr(restaurant, field)

            if options["force"] or not current_value:
                setattr(restaurant, field, value)
                changed_fields.append(field)

        if not changed_fields:
            self.stdout.write(
                self.style.WARNING(
                    "Profile already contains data. Nothing was changed."
                )
            )
            return

        restaurant.save()

        self.stdout.write(
            self.style.SUCCESS(
                f"GAIA ROOTS profile seeded. Updated: {', '.join(changed_fields)}"
            )
        )