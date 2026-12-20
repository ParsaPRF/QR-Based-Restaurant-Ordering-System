# مستندات سامانه سفارش‌گیری رستوران مبتنی بر QR

این مجموعه نیازمندی‌ها، وضعیت پیاده‌سازی فعلی، معماری، مدل دامنه، API، تصمیم‌های معماری و راهنماهای اجرای محلی را پوشش می‌دهد.

> **مبنای وضعیت:** ۲۰ دسامبر ۲۰۲۶، شاخه `main` در Commit `1cefa35`. مبنای فعلی شامل منوی عمومی و جزئیات مواد اولیه، احراز OTP مشتری، شناسایی میز با QR/ورود دستی، Checkout و Verify زرین‌پال، آماده‌سازی آشپزخانه، تحویل توسط Service، نقش‌های عملیاتی کارکنان و Routeهای توسعه‌ای OpenAPI/Swagger/ReDoc است. مسیرهای مدیریت React هنوز Placeholder هستند و مدیریت از Django Admin انجام می‌شود. مخزن همچنان MVP برای توسعه و Demo محلی است و Production-ready نیست.

[English](README.md)

## از کجا شروع کنم؟

| سند | کاربرد |
|---|---|
| [معرفی پروژه](01-project/overview.fa.md) | مسئله، کاربران و اهداف محصول |
| [محدوده MVP](01-project/scope-and-mvp.fa.md) | قابلیت‌های داخل و خارج محدوده |
| [وضعیت پیاده‌سازی](02-requirements/implementation-status.fa.md) | قابلیت‌های موجود، ناقص، غایب و نیازمند آزمون خارجی |
| [نیازمندی‌ها](02-requirements/README.fa.md) | مرجع FR/BR/NFR |
| [نمای کلی معماری](04-architecture/architecture-overview.fa.md) | مؤلفه‌ها و مرزهای فعلی |
| [طرح API و مرجع OpenAPI](06-system-design/api-outline.fa.md) | مسیرهای Runtime و نشانی Swagger UI/ReDoc (فقط در حالت DEBUG) |
| [مدل دامنه مواد اولیه و افزودنی‌ها](05-domain-model/catalog-ingredients-and-addons.fa.md) | ترکیب غذا، رابطه‌های مواد اولیه، افزودنی‌ها و ساختار API عمومی |
| [طراحی پنل مدیریت](06-system-design/management-panel-design.fa.md) | مرز Frontend، APIهای مدیریتی، نقش‌ها و صفحات هدف |
| [طراحی کلاس‌های مدیریت](05-modeling/management-class-design.fa.md) | کلاس‌های پیشنهادی Dashboard و مرزهای Domain |
| [راهنمای Demo با Docker](08-operations/docker-demo-runbook.fa.md) | اجرای محلی و عملیات سرویس‌ها |
| [سناریوی Demo MVP](08-operations/mvp-demo-runbook.fa.md) | آماده‌سازی نقش‌ها و اجرای سناریوی مشتری تا تحویل سفارش |
| [گردش‌کار Git](08-operations/git-workflow.fa.md) | Branch، اعتبارسنجی و Commit |
| [راهنمای CI](08-operations/ci-runbook.fa.md) | بررسی و تست خودکار Backend و Frontend |
| [راهنمای مدیریت کاتالوگ](08-operations/catalog-admin-guide.fa.md) | مدیریت مواد اولیه، افزودنی‌ها و تصاویر از Django Admin |
| [Seed منوی GAIA ROOTS](08-operations/gaia-roots-seed.fa.md) | محدوده داده‌های نمایشی و نحوه اجرای Seed |

## خلاصه وضعیت ماژول‌ها

| حوزه | وضعیت |
|---|---|
| Identity / Customer Auth | پیاده‌سازی شده: User سفارشی، OTP، Rate Limit در Redis، Refresh Cookie، CSRF و ابطال Token |
| Catalog | پیاده‌سازی شده: API منوی عمومی، نمایش مواد اولیه فعال، افزودنی‌ها و بارگذاری تصویر در Django Admin |
| Tables | پیاده‌سازی شده: QR/ورود دستی، TableSession، اتصال مشتری، انقضا و ابطال |
| Restaurant Settings | پیاده‌سازی شده: تنظیمات تک‌نمونه و ساعت کاری مشترک؛ ساعت عبوری از نیمه‌شب رد می‌شود |
| Orders | پیاده‌سازی شده: Checkout، Idempotency، Snapshot، گردش Kitchen/Service، تحویل و OrderActivity |
| Payments | پیاده‌سازی شده: Payment/PaymentAttempt، درخواست پرداخت و Verify زرین‌پال |
| Staff Access | پیاده‌سازی شده برای عملیات: نقش‌های CUSTOMER/KITCHEN/SERVICE/MANAGER و Permission سمت سرور؛ مدیریت حساب از Django Admin |
| Notifications | ناقص: سرویس ارسال SMS در Customer Auth؛ بدون اپ مستقل تاریخچه اعلان |
| Cancellation / Refund | پیاده‌سازی نشده |
| پنل مدیریت React | Placeholder؛ مدیریت از Django Admin انجام می‌شود |

پیش از فرض‌کردن در دسترس بودن هر قابلیت، [ماتریس وضعیت پیاده‌سازی](02-requirements/implementation-status.fa.md) را ببین.

## قرارداد زبان مستندات

- `.en.md`: نسخه انگلیسی.
- `.fa.md`: نسخه فارسی.
- فایل‌های قدیمی بدون پسوند زبان فقط برای سازگاری لینک‌ها باقی می‌مانند؛ نسخه‌های زبان‌دار مرجع و قابل نگهداری‌اند. یک نسخه Legacy را جداگانه ویرایش نکن.

## محدودیت‌های مهم

- پیشوند API برابر `/api/v1/` است.
- مبالغ داخلی تومان صحیح و از نوع Decimal هستند.
- سفارش فقط بعد از Verify موفق پرداخت در صف آشپزخانه نمایش داده می‌شود.
- Docker Demo از HTTP و `DJANGO_DEBUG=True` استفاده می‌کند و نباید عمومی شود.
- Schema تولیدشده OpenAPI (/api/schema/)، Swagger UI (/api/docs/) و ReDoc (/api/redoc/) فقط با DJANGO_DEBUG=True ثبت می‌شوند.
- لغو/Refund و انقضای خودکار پرداخت معلق، طراحی آینده‌اند و قابلیت اجرایی فعلی نیستند.
