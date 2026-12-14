from datetime import time
from decimal import Decimal

from django.core.management.base import BaseCommand
from django.db import transaction

from apps.catalog.models import Addon, Category, MenuItem, MenuItemAddon
from apps.restaurant_settings.models import RestaurantSettings
from apps.tables.models import RestaurantTable


DEMO_ACCESS_CODE = "123456"

CATEGORIES = (
    {"name": "برگر", "slug": "burgers", "icon": "utensils", "sort_order": 1},
    {"name": "پیتزا", "slug": "pizzas", "icon": "pizza", "sort_order": 2},
    {"name": "پیش‌غذا", "slug": "sides", "icon": "salad", "sort_order": 3},
    {"name": "نوشیدنی", "slug": "drinks", "icon": "coffee", "sort_order": 4},
)

ADDONS = (
    {"key": "cheese", "name": "پنیر اضافه", "description": "یک لایه پنیر اضافه"},
    {"key": "mushroom", "name": "قارچ", "description": "قارچ تفت‌داده‌شده"},
    {"key": "jalapeno", "name": "هالوپینو", "description": "فلفل هالوپینو"},
    {"key": "onion", "name": "پیاز کاراملی", "description": "پیاز کاراملی‌شده"},
    {"key": "patty", "name": "برگر اضافه", "description": "یک عدد پَتی اضافه"},
)

MENU_ITEMS = (
    {
        "category": "burgers", "name": "برگر کلاسیک", "price": 285000,
        "description": "برگر گوشت، کاهو، گوجه و سس مخصوص.",
        "addons": {"cheese": 35000, "mushroom": 45000, "jalapeno": 25000, "onion": 20000, "patty": 120000},
    },
    {
        "category": "burgers", "name": "چیزبرگر", "price": 325000,
        "description": "برگر گوشت با پنیر، کاهو و سس مخصوص.",
        "addons": {"mushroom": 45000, "jalapeno": 25000, "onion": 20000, "patty": 120000},
    },
    {
        "category": "burgers", "name": "دابل برگر", "price": 425000,
        "description": "دو لایه برگر گوشت با مخلفات تازه.",
        "addons": {"cheese": 35000, "mushroom": 45000, "jalapeno": 25000, "onion": 20000},
    },
    {
        "category": "pizzas", "name": "پیتزا مارگاریتا", "price": 310000,
        "description": "سس گوجه، پنیر موزارلا و ریحان.",
        "addons": {"cheese": 50000, "mushroom": 45000, "jalapeno": 25000},
    },
    {
        "category": "pizzas", "name": "پیتزا پپرونی", "price": 390000,
        "description": "پپرونی، پنیر موزارلا و سس گوجه.",
        "addons": {"cheese": 50000, "mushroom": 45000, "jalapeno": 25000},
    },
    {
        "category": "pizzas", "name": "پیتزا مرغ و آلفردو", "price": 370000,
        "description": "مرغ گریل‌شده، سس آلفردو و پنیر.",
        "addons": {"cheese": 50000, "mushroom": 45000},
    },
    {
        "category": "sides", "name": "سیب‌زمینی سرخ‌کرده", "price": 95000,
        "description": "سیب‌زمینی سرخ‌شده با ادویه مخصوص.", "addons": {},
    },
    {
        "category": "sides", "name": "سیب‌زمینی ودجز", "price": 110000,
        "description": "سیب‌زمینی تنوری با ادویه.", "addons": {},
    },
    {
        "category": "sides", "name": "سالاد سزار", "price": 185000,
        "description": "کاهو، مرغ گریل‌شده، نان کروتان و سس سزار.", "addons": {},
    },
    {
        "category": "drinks", "name": "نوشابه", "price": 35000,
        "description": "نوشابه قوطی.", "addons": {},
    },
    {
        "category": "drinks", "name": "آیس کافی", "price": 95000,
        "description": "قهوه سرد با شیر.", "addons": {},
    },
    {
        "category": "drinks", "name": "لیموناد", "price": 75000,
        "description": "لیموناد تازه و خنک.", "addons": {},
    },
)


class Command(BaseCommand):
    help = "Create repeatable demo catalog, tables, and restaurant settings."

    @transaction.atomic
    def handle(self, *args, **options):
        categories = {}
        for row in CATEGORIES:
            category, _ = Category.objects.update_or_create(
                slug=row["slug"],
                defaults={
                    "name": row["name"],
                    "icon": row["icon"],
                    "is_active": True,
                    "sort_order": row["sort_order"],
                },
            )
            categories[row["slug"]] = category

        addons = {}
        for row in ADDONS:
            addon, _ = Addon.objects.update_or_create(
                name=row["name"],
                defaults={
                    "description": row["description"],
                    "is_active": True,
                },
            )
            addons[row["key"]] = addon

        for index, row in enumerate(MENU_ITEMS, start=1):
            item, _ = MenuItem.objects.update_or_create(
                category=categories[row["category"]],
                name=row["name"],
                defaults={
                    "description": row["description"],
                    "price": Decimal(row["price"]),
                    "is_available": True,
                    "sort_order": index,
                },
            )

            for sort_order, (addon_key, addon_price) in enumerate(row["addons"].items(), start=1):
                MenuItemAddon.objects.update_or_create(
                    menu_item=item,
                    addon=addons[addon_key],
                    defaults={
                        "price": Decimal(addon_price),
                        "is_available": True,
                        "sort_order": sort_order,
                    },
                )

        tables_created = 0
        for number in range(1, 9):
            table, created = RestaurantTable.objects.update_or_create(
                table_number=str(number),
                defaults={"is_active": True, "deactivated_at": None},
            )
            tables_created += int(created)
            if not table.check_access_code(DEMO_ACCESS_CODE):
                table.set_access_code(DEMO_ACCESS_CODE)

        restaurant = RestaurantSettings.get_solo()
        restaurant.opening_time = time(0, 0)
        restaurant.closing_time = time(23, 59, 59)
        restaurant.orders_enabled = True
        restaurant.timezone = "Asia/Tehran"
        restaurant.save()

        self.stdout.write(self.style.SUCCESS(
            "Demo data is ready: 4 categories, 12 menu items, 5 addons, "
            f"8 tables ({tables_created} newly created)."
        ))
        self.stdout.write("Demo manual table access code: 123456")
        self.stdout.write("Restaurant ordering: enabled (Asia/Tehran, all day)")
        self.stdout.write(self.style.WARNING(
            "Demo-only: table access codes and restaurant hours are reset to demo values."
        ))
