from decimal import Decimal
from pathlib import Path

from django.core.files import File

from django.core.management.base import BaseCommand
from django.db import transaction

from apps.catalog.models import (
    Addon,
    Category,
    Ingredient,
    MenuItem,
    MenuItemAddon,
    MenuItemIngredient,
)


CATEGORIES = (
    {"slug": "gaia-burgers", "name": "برگرهای گیاهی", "icon": "utensils", "sort_order": 1},
    {"slug": "gaia-pizzas", "name": "پیتزاهای گیاهی", "icon": "pizza", "sort_order": 2},
    {"slug": "gaia-roots-greens", "name": "پیش‌غذا و کاسه‌های سبز", "icon": "salad", "sort_order": 3},
    {"slug": "gaia-botanical-drinks", "name": "نوشیدنی‌های گیاهی", "icon": "coffee", "sort_order": 4},
)

INGREDIENTS = {
    "vegan_brioche": ("نان بریوش گیاهی", "نان نرم و تازه با ترکیبات کاملاً گیاهی."),
    "plant_patty": ("پَتی گیاهی", "برگر گیاهی بر پایه پروتئین‌های گیاهی."),
    "beet_patty": ("پَتی چغندر", "پَتی گیاهی تهیه‌شده با چغندر و ادویه‌های معطر."),
    "mushroom_patty": ("پَتی قارچ", "پَتی گیاهی با بافت و عطر قارچ."),
    "mushroom": ("قارچ جنگلی", "قارچ تازه با طعم عمیق و بافت گوشتی."),
    "lettuce": ("کاهوی تازه", "کاهوی تازه و ترد."),
    "tomato": ("گوجه‌فرنگی", "گوجه‌فرنگی تازه و آبدار."),
    "red_onion": ("پیاز قرمز", "پیاز قرمز تازه و خلال‌شده."),
    "caramelized_onion": ("پیاز کاراملی", "پیاز آرام‌پخته با طعم شیرین و ملایم."),
    "vegan_cheese": ("پنیر گیاهی", "پنیر بدون ترکیبات لبنی."),
    "smoky_bbq": ("سس باربیکیو دودی", "سس گیاهی با طعم دودی و شیرین."),
    "house_sauce": ("سس مخصوص گایا", "سس اختصاصی گیاهی با طعمی متعادل."),
    "pickles": ("خیارشور", "خیارشور ترد و برش‌خورده."),
    "pizza_dough": ("خمیر پیتزای خمیرترش", "خمیر دست‌ساز با تخمیر طبیعی."),
    "tomato_sauce": ("سس گوجه پیتزا", "سس گوجه‌فرنگی معطر برای پیتزا."),
    "basil": ("ریحان تازه", "برگ ریحان تازه و خوش‌عطر."),
    "olives": ("زیتون کالاماتا", "زیتون سیاه با طعم غنی مدیترانه‌ای."),
    "artichoke": ("مغز آرتیشو", "قسمت لطیف و خوراکی آرتیشو."),
    "bell_pepper": ("فلفل دلمه‌ای کبابی", "فلفل دلمه‌ای کبابی و شیرین."),
    "zucchini": ("کدو سبز گریل‌شده", "کدو سبز تازه و گریل‌شده."),
    "arugula": ("روکولا", "سبزی تازه با طعمی کمی تند و فلفلی."),
    "potato": ("سیب‌زمینی", "سیب‌زمینی تازه."),
    "cauliflower": ("گل‌کلم", "گل‌کلم تازه و خردشده."),
    "chickpeas": ("نخود", "نخود پخته و آماده مصرف."),
    "quinoa": ("کینوا", "دانه کینوا پخته و مغذی."),
    "beetroot": ("چغندر", "چغندر تازه و شیرین."),
    "spinach": ("اسفناج بیبی", "برگ‌های کوچک و لطیف اسفناج."),
    "pumpkin_seeds": ("تخمه کدو", "مغز تخمه کدو برای افزودن بافت و طعم."),
    "lemon": ("آب لیموترش تازه", "آب لیموترش تازه و طبیعی."),
    "mint": ("نعناع تازه", "برگ نعناع تازه و معطر."),
    "berry_mix": ("ترکیب بری‌ها", "ترکیبی از توت‌های رنگارنگ و خوش‌طعم."),
    "hibiscus": ("گل ختمی", "گل خشک‌شده برای تهیه دمنوش و نوشیدنی."),
    "matcha": ("پودر ماچا", "پودر چای سبز ماچا باکیفیت."),
    "oat_milk": ("شیر جو دوسر", "شیر گیاهی تهیه‌شده از جو دوسر."),
    "ice": ("یخ", "یخ قالبی برای سرو نوشیدنی."),
    "maple_syrup": ("شیره افرا", "شیرین‌کننده طبیعی با طعم ملایم."),
    "garlic": ("سیر", "سیر تازه و خردشده."),
    "tahini": ("ارده", "ارده تهیه‌شده از کنجد."),
    "olive_oil": ("روغن زیتون فرابکر", "روغن زیتون باکیفیت و معطر."),
    "smoked_paprika": ("پاپریکای دودی", "ادویه فلفل قرمز با عطر دودی."),
}

# Addon records are reusable options; prices are set per menu item below.
ADDONS = {
    "vegan_cheese": ("پنیر گیاهی اضافه", "یک وعده پنیر کاملاً گیاهی اضافه."),
    "mushroom": ("قارچ اضافه", "یک وعده قارچ تازه و تفت‌داده‌شده."),
    "plant_patty": ("پَتی گیاهی اضافه", "یک عدد پَتی گیاهی اضافه."),
    "avocado": ("آووکادو", "برش‌های تازه آووکادو."),
    "caramelized_onion": ("پیاز کاراملی اضافه", "یک وعده پیاز کاراملی‌شده."),
    "olives": ("زیتون اضافه", "یک وعده زیتون کالاماتا."),
    "oat_milk": ("شیر جو دوسر اضافه", "مقدار بیشتری شیر جو دوسر."),
    "maple_syrup": ("شیره افرا اضافه", "مقدار بیشتری شیرین‌کننده طبیعی شیره افرا."),
}

# Ingredient tuple: (key, quantity, unit, optional).
# Addon tuple: (key, price in Toman).
# All prices and ingredient quantities are illustrative portfolio/demo values.
MENU_ITEMS = (
    {
        "category": "gaia-burgers", "old_name": "Forest Mushroom Burger",
        "image": "forest-mushroom-burger.jpg",
        "name": "برگر قارچ جنگلی", "price": 385000, "sort_order": 1,
        "description": "برگری کاملاً گیاهی با پَتی قارچ، قارچ جنگلی تازه، پیاز کاراملی و سس مخصوص گایا؛ انتخابی خوش‌عطر و سرشار از طعم.",
        "ingredients": [
            ("vegan_brioche", "1", "pcs", False), ("mushroom_patty", "1", "pcs", False),
            ("mushroom", "70", "g", False), ("caramelized_onion", "35", "g", False),
            ("lettuce", "20", "g", False), ("house_sauce", "25", "g", False),
            ("vegan_cheese", "20", "g", True),
        ],
        "addons": [
            ("vegan_cheese", 45000), ("mushroom", 40000), ("plant_patty", 125000),
            ("avocado", 65000), ("caramelized_onion", 25000),
        ],
    },
    {
        "category": "gaia-burgers", "old_name": "Root Beet Burger",
        "image": "beet-burger.jpg",
        "name": "برگر چغندر", "price": 365000, "sort_order": 2,
        "description": "برگری رنگارنگ با پَتی چغندر، سبزیجات تازه، پیاز قرمز و سس لیمو و ارده؛ ترکیبی متفاوت با طعمی تازه و متعادل.",
        "ingredients": [
            ("vegan_brioche", "1", "pcs", False), ("beet_patty", "1", "pcs", False),
            ("beetroot", "45", "g", False), ("lettuce", "20", "g", False),
            ("red_onion", "20", "g", False), ("tahini", "20", "g", False),
            ("lemon", "10", "ml", False), ("vegan_cheese", "20", "g", True),
        ],
        "addons": [
            ("vegan_cheese", 45000), ("mushroom", 40000), ("plant_patty", 125000),
            ("avocado", 65000), ("caramelized_onion", 25000),
        ],
    },
    {
        "category": "gaia-burgers", "old_name": "Smoky BBQ Burger",
        "image": "smoky-bbq-burger.jpg",
        "name": "برگر باربیکیو دودی", "price": 395000, "sort_order": 3,
        "description": "پَتی گیاهی با سس باربیکیو دودی، کاهوی ترد، گوجه تازه و پیاز کاراملی؛ مناسب علاقه‌مندان به طعم‌های عمیق و دودی.",
        "ingredients": [
            ("vegan_brioche", "1", "pcs", False), ("plant_patty", "1", "pcs", False),
            ("smoky_bbq", "30", "g", False), ("lettuce", "20", "g", False),
            ("caramelized_onion", "35", "g", False), ("tomato", "30", "g", False),
            ("vegan_cheese", "20", "g", True),
        ],
        "addons": [
            ("vegan_cheese", 45000), ("mushroom", 40000), ("plant_patty", 125000),
            ("avocado", 65000), ("caramelized_onion", 25000),
        ],
    },
    {
        "category": "gaia-pizzas", "old_name": "Wild Mushroom Pizza",
        "image": "forest-mushroom-pizza.jpg",
        "name": "پیتزای قارچ جنگلی", "price": 425000, "sort_order": 4,
        "description": "پیتزای خمیرترش با قارچ جنگلی، پنیر گیاهی، سیر و روغن زیتون؛ با طعمی عمیق و عطری دلنشین.",
        "ingredients": [
            ("pizza_dough", "1", "pcs", False), ("tomato_sauce", "60", "g", False),
            ("mushroom", "100", "g", False), ("vegan_cheese", "70", "g", False),
            ("garlic", "5", "g", False), ("olive_oil", "10", "ml", False),
            ("arugula", "15", "g", True),
        ],
        "addons": [
            ("vegan_cheese", 55000), ("mushroom", 45000), ("olives", 30000),
            ("caramelized_onion", 25000),
        ],
    },
    {
        "category": "gaia-pizzas", "old_name": "Mediterranean Garden Pizza",
        "image": "mediterranean-garden-pizza.jpg",
        "name": "پیتزای باغ مدیترانه‌ای", "price": 415000, "sort_order": 5,
        "description": "پیتزایی گیاهی با زیتون کالاماتا، آرتیشو، فلفل دلمه‌ای کبابی و کدو سبز؛ الهام‌گرفته از طعم‌های مدیترانه.",
        "ingredients": [
            ("pizza_dough", "1", "pcs", False), ("tomato_sauce", "55", "g", False),
            ("vegan_cheese", "65", "g", False), ("olives", "25", "g", False),
            ("artichoke", "35", "g", False), ("bell_pepper", "40", "g", False),
            ("zucchini", "40", "g", False), ("basil", "5", "g", True),
        ],
        "addons": [
            ("vegan_cheese", 55000), ("mushroom", 45000), ("olives", 30000),
            ("caramelized_onion", 25000),
        ],
    },
    {
        "category": "gaia-pizzas", "old_name": "Smoky Harvest Pizza",
        "image": "smoky-harvest-pizza.jpg",
        "name": "پیتزای برداشت دودی", "price": 435000, "sort_order": 6,
        "description": "پیتزایی با سس دودی، سبزیجات کبابی، پیاز قرمز و تخمه کدو؛ ترکیبی گرم و دلچسب با الهام از محصولات فصل.",
        "ingredients": [
            ("pizza_dough", "1", "pcs", False), ("smoky_bbq", "35", "g", False),
            ("vegan_cheese", "60", "g", False), ("pumpkin_seeds", "15", "g", False),
            ("zucchini", "45", "g", False), ("bell_pepper", "40", "g", False),
            ("red_onion", "25", "g", False), ("arugula", "10", "g", True),
        ],
        "addons": [
            ("vegan_cheese", 55000), ("mushroom", 45000), ("olives", 30000),
            ("caramelized_onion", 25000),
        ],
    },
    {
        "category": "gaia-roots-greens", "old_name": "GAIA Loaded Fries",
        "image": "gaia-fries.jpg",
        "name": "سیب‌زمینی ویژه گایا", "price": 245000, "sort_order": 7,
        "description": "سیب‌زمینی طلایی و برشته با ادویه دودی، سس باربیکیو و سس مخصوص گایا؛ همراه با سبزیجات معطر.",
        "ingredients": [
            ("potato", "220", "g", False), ("smoky_bbq", "25", "g", False),
            ("house_sauce", "25", "g", False), ("mint", "3", "g", True),
            ("smoked_paprika", "2", "g", False), ("vegan_cheese", "25", "g", True),
        ],
        "addons": [
            ("vegan_cheese", 45000), ("mushroom", 40000), ("avocado", 65000),
        ],
    },
    {
        "category": "gaia-roots-greens", "old_name": "Crispy Cauliflower",
        "image": "crispy-cauliflower.jpg",
        "name": "گل‌کلم سوخاری ترد", "price": 265000, "sort_order": 8,
        "description": "تکه‌های گل‌کلم با پوششی ترد و ادویه پاپریکای دودی، همراه با دیپ لیمو و ارده؛ پیش‌غذایی سبک و خوش‌طعم.",
        "ingredients": [
            ("cauliflower", "200", "g", False), ("tahini", "30", "g", False),
            ("lemon", "15", "ml", False), ("garlic", "4", "g", False),
            ("smoked_paprika", "2", "g", False), ("olive_oil", "10", "ml", False),
        ],
        "addons": [
            ("vegan_cheese", 45000), ("mushroom", 40000),
        ],
    },
    {
        "category": "gaia-roots-greens", "old_name": "Harvest Bowl",
        "image": "harvest-bowl.jpg",
        "name": "کاسه سبز فصل برداشت", "price": 325000, "sort_order": 9,
        "description": "کاسه‌ای مغذی از کینوا، نخود، چغندر کبابی، اسفناج تازه و تخمه کدو؛ همراه با چاشنی لیمو و ارده.",
        "ingredients": [
            ("quinoa", "90", "g", False), ("chickpeas", "80", "g", False),
            ("beetroot", "60", "g", False), ("spinach", "30", "g", False),
            ("pumpkin_seeds", "12", "g", False), ("tahini", "20", "g", True),
            ("lemon", "15", "ml", False), ("olive_oil", "8", "ml", False),
        ],
        "addons": [
            ("avocado", 65000), ("mushroom", 40000),
        ],
    },
    {
        "category": "gaia-botanical-drinks", "old_name": "Fresh Mint Lemonade",
        "image": "mint-lemonade.jpg",
        "name": "لیموناد نعناع تازه", "price": 135000, "sort_order": 10,
        "description": "ترکیبی خنک از آب لیموترش تازه، نعناع معطر و یخ؛ نوشیدنی‌ای شاداب برای روزهای گرم.",
        "ingredients": [
            ("lemon", "45", "ml", False), ("mint", "8", "g", False),
            ("ice", "120", "g", False), ("maple_syrup", "15", "ml", True),
        ],
        "addons": [
            ("maple_syrup", 15000),
        ],
    },
    {
        "category": "gaia-botanical-drinks", "old_name": "Berry Hibiscus Cooler",
        "image": "berry-hibiscus-cooler.jpg",
        "name": "کولر بری و گل ختمی", "price": 155000, "sort_order": 11,
        "description": "نوشیدنی خنک با عصاره گل ختمی، ترکیب توت‌های جنگلی و کمی آب لیموترش؛ با رنگی چشم‌نواز و طعمی میوه‌ای.",
        "ingredients": [
            ("hibiscus", "8", "g", False), ("berry_mix", "65", "g", False),
            ("lemon", "15", "ml", False), ("ice", "120", "g", False),
            ("maple_syrup", "12", "ml", True),
        ],
        "addons": [
            ("maple_syrup", 15000),
        ],
    },
    {
        "category": "gaia-botanical-drinks", "old_name": "Iced Matcha Latte",
        "image": "iced-matcha-latte.jpg",
        "name": "ماچا لاته سرد", "price": 165000, "sort_order": 12,
        "description": "ماچای باکیفیت و خوش‌رنگ ترکیب‌شده با شیر جو دوسر و یخ؛ نوشیدنی‌ای لطیف با طعمی گیاهی و متعادل.",
        "ingredients": [
            ("matcha", "3", "g", False), ("oat_milk", "220", "ml", False),
            ("ice", "100", "g", False), ("maple_syrup", "10", "ml", True),
        ],
        "addons": [
            ("oat_milk", 25000), ("maple_syrup", 15000),
        ],
    },
)


class Command(BaseCommand):
    help = "Create or update the Persian GAIA ROOTS demo menu and fill missing item photos."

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

        ingredients = {}
        for key, (name, description) in INGREDIENTS.items():
            ingredient, _ = Ingredient.objects.update_or_create(
                slug=f"gaia-{key}",
                defaults={"name": name, "description": description, "is_active": True},
            )
            ingredients[key] = ingredient

        addons = {}
        for key, (name, description) in ADDONS.items():
            addon, _ = Addon.objects.update_or_create(
                name=name,
                defaults={"description": description, "is_active": True},
            )
            addons[key] = addon

        created_items = updated_items = 0
        created_ingredient_links = updated_ingredient_links = 0
        created_addon_links = updated_addon_links = 0

        for row in MENU_ITEMS:
            category = categories[row["category"]]
            item = MenuItem.objects.filter(
                category=category,
                name__in=(row["old_name"], row["name"]),
            ).first()

            if item is None:
                item = MenuItem.objects.create(
                    category=category,
                    name=row["name"],
                    description=row["description"],
                    price=Decimal(row["price"]),
                    is_available=True,
                    sort_order=row["sort_order"],
                )
                created_items += 1
            else:
                item.name = row["name"]
                item.description = row["description"]
                item.price = Decimal(row["price"])
                item.is_available = True
                item.sort_order = row["sort_order"]
                item.save(update_fields=[
                    "name", "description", "price", "is_available", "sort_order", "updated_at"
                ])
                updated_items += 1

            if not item.image:
                photo = Path(__file__).resolve().parents[2] / "seed_images" / row["image"]
                with photo.open("rb") as source:
                    item.image.save(photo.name, File(source), save=False)
                item.save(update_fields=["image"])

            for sort_order, (key, quantity, unit, is_optional) in enumerate(
                row["ingredients"], start=1
            ):
                _, created = MenuItemIngredient.objects.update_or_create(
                    menu_item=item,
                    ingredient=ingredients[key],
                    defaults={
                        "quantity": Decimal(quantity),
                        "unit": unit,
                        "is_optional": is_optional,
                        "sort_order": sort_order,
                    },
                )
                if created:
                    created_ingredient_links += 1
                else:
                    updated_ingredient_links += 1

            for sort_order, (key, price) in enumerate(row["addons"], start=1):
                _, created = MenuItemAddon.objects.update_or_create(
                    menu_item=item,
                    addon=addons[key],
                    defaults={
                        "price": Decimal(price),
                        "is_available": True,
                        "sort_order": sort_order,
                    },
                )
                if created:
                    created_addon_links += 1
                else:
                    updated_addon_links += 1

        self.stdout.write(self.style.SUCCESS(
            "منوی فارسی GAIA ROOTS آماده شد: "
            f"{len(CATEGORIES)} دسته‌بندی، "
            f"{created_items} غذای جدید و {updated_items} غذای به‌روزشده، "
            f"{len(INGREDIENTS)} ماده اولیه، "
            f"{created_ingredient_links} ارتباط ماده اولیه جدید و "
            f"{updated_ingredient_links} ارتباط به‌روزشده، "
            f"{len(ADDONS)} افزودنی و "
            f"{created_addon_links} ارتباط افزودنی جدید و "
            f"{updated_addon_links} ارتباط افزودنی به‌روزشده."
        ))
        self.stdout.write(
            "فقط دسته‌بندی‌ها، غذاها، مواد اولیه، افزودنی‌ها و ارتباط‌های آن‌ها تغییر کردند؛ "
            "تنظیمات رستوران، میزها، سفارش‌ها و تصاویر قبلی دست‌نخورده ماندند."
        )
        self.stdout.write(
            "قیمت‌ها و مقادیر صرفاً نمایشی هستند. عکس‌های نمونه فقط برای غذاهای بدون تصویر اضافه می‌شوند."
        )
