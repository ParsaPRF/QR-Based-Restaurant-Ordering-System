# مستندات سامانه سفارش‌گیری رستوران مبتنی بر QR

این مجموعه نیازمندی‌ها، وضعیت پیاده‌سازی فعلی، معماری، مدل دامنه، API، تصمیم‌های معماری و راهنماهای اجرای محلی را پوشش می‌دهد.

> **مبنای وضعیت:** ۲۱ دسامبر ۲۰۲۶، بر اساس محتوای شاخه `feature/management-implementation`. Snapshot فعلی جریان سفارش مشتری، گردش نقش‌محور Kitchen/Service، Dashboard مدیر، مدیریت دسته/غذا، Provisioning کارکنان، مدیریت میز و QRهای دارای انقضا/قابلیت ابطال را شامل می‌شود. صفحه‌های Orders و Settings در پنل React هنوز Placeholder هستند. مخزن همچنان MVP برای توسعه و Demo محلی است و Production-ready نیست.

[English](README.md)

## از کجا شروع کنم؟

| سند | کاربرد |
|---|---|
| [معرفی پروژه](01-project/overview.fa.md) | مسئله، کاربران و اهداف محصول |
| [محدوده MVP](01-project/scope-and-mvp.fa.md) | قابلیت‌های داخل و خارج محدوده |
| [وضعیت پیاده‌سازی](02-requirements/implementation-status.fa.md) | قابلیت‌های موجود، ناقص، غایب، نیازمند آزمون خارجی و شواهد اعتبارسنجی |
| [نیازمندی‌ها](02-requirements/README.fa.md) | مرجع FR/BR/NFR |
| [نمای کلی معماری](04-architecture/architecture-overview.fa.md) | مؤلفه‌ها و مرزهای فعلی |
| [پیکربندی Backend](04-architecture/backend-configuration.fa.md) | متغیرهای محیطی، تنظیمات Runtime و عمر Token/Session |
| [طرح API و مرجع OpenAPI](06-system-design/api-outline.fa.md) | مسیرهای Runtime و نشانی Swagger UI/ReDoc (فقط در حالت DEBUG) |
| [مدل دامنه مواد اولیه و افزودنی‌ها](05-domain-model/catalog-ingredients-and-addons.fa.md) | ترکیب غذا، رابطه‌های مواد اولیه، افزودنی‌ها و ساختار API عمومی |
| [طراحی پنل مدیریت](06-system-design/management-panel-design.fa.md) | صفحه‌های پیاده‌سازی‌شده مدیر، مرز امنیتی و محدوده باقی‌مانده |
| [طراحی کلاس‌های مدیریت](05-modeling/management-class-design.fa.md) | کلاس‌های Dashboard و مرزهای Domain |
| [راهبرد Docker](08-operations/docker-strategy.fa.md) | سرویس‌های محلی و رفتار عملیاتی آن‌ها |
| [راهنمای مدیریت میز و QR](08-operations/table-qr-admin-runbook.fa.md) | پنل مدیر، انقضا، Rotate، ابطال تکی/سراسری QR و نکات ایمنی |
| [راهنمای Demo با Docker](08-operations/docker-demo-runbook.fa.md) | اجرای محلی و عملیات سرویس‌ها |
| [سناریوی Demo MVP](08-operations/mvp-demo-runbook.fa.md) | آماده‌سازی نقش‌ها و اجرای سناریوی مشتری تا تحویل سفارش |
| [گردش‌کار Git](08-operations/git-workflow.fa.md) | Branch، اعتبارسنجی و Commit |
| [راهنمای CI](08-operations/ci-runbook.fa.md) | بررسی و تست خودکار Backend و Frontend |
| [راهنمای مدیریت کاتالوگ](08-operations/catalog-admin-guide.fa.md) | تنظیمات دامنه‌ای مواد اولیه، افزودنی‌ها و تصاویر از Django Admin |

## خلاصه وضعیت ماژول‌ها

| حوزه | وضعیت |
|---|---|
| Identity / Customer Auth | پیاده‌سازی شده: User سفارشی، OTP، Rate Limit در Redis، Refresh Cookie، CSRF و ابطال Token |
| Catalog | پیاده‌سازی شده: منوی عمومی و مواد اولیه؛ API/UI مدیر دسته‌بندی و غذا را پوشش می‌دهد؛ مدیریت پیشرفته مواد اولیه/افزودنی در Django Admin باقی است |
| Tables | پیاده‌سازی شده: QR/ورود دستی، TableSession، پنل/API مدیریت میز، انقضای پیش‌فرض ۳۰روزه QR، Rotate و ابطال تکی/سراسری |
| Restaurant Settings | تنظیمات دامنه‌ای و ساعت کاری پیاده‌سازی شده؛ صفحه/API ویرایش توسط مدیر در پنل React هنوز آینده است |
| Orders | پیاده‌سازی شده: Checkout، Idempotency، Snapshot، گردش Kitchen/Service، تحویل و OrderActivity |
| Payments | پیاده‌سازی‌شده در کد: Payment/PaymentAttempt، درخواست پرداخت و Verify زرین‌پال؛ تراکنش واقعی Sandbox هنوز جداگانه تأیید نشده است |
| Staff Access | پیاده‌سازی شده: نقش‌های عملیاتی و Provisioning حساب‌های `KITCHEN`/`SERVICE` توسط مدیر؛ حساب Manager باید از مسیر مورداعتماد از پیش ایجاد شود |
| پنل مدیریت React | بخشی پیاده‌سازی شده: ورود، Dashboard، Catalog، Tables و Staff؛ صفحه‌های Orders و Settings هنوز Placeholder هستند |
| Notifications | ناقص: سرویس ارسال SMS در Customer Auth؛ بدون اپ مستقل تاریخچه اعلان |
| Cancellation / Refund | پیاده‌سازی نشده |

پیش از فرض‌کردن در دسترس بودن هر قابلیت، [ماتریس وضعیت پیاده‌سازی](02-requirements/implementation-status.fa.md) را ببین.

## قرارداد زبان مستندات

- `.en.md`: نسخه انگلیسی.
- `.fa.md`: نسخه فارسی.
- فایل‌های قدیمی بدون پسوند زبان فقط برای سازگاری لینک‌ها باقی می‌مانند؛ نسخه‌های زبان‌دار مرجع و قابل نگهداری‌اند. یک نسخه Legacy را جداگانه ویرایش نکن.

## محدودیت‌های مهم

- پیشوند API برابر `/api/v1/` است.
- مبالغ داخلی تومان صحیح و از نوع Decimal هستند.
- سفارش فقط بعد از Verify موفق پرداخت در صف آشپزخانه نمایش داده می‌شود.
- QR به‌صورت پیش‌فرض ۳۰ روز اعتبار دارد؛ `TABLE_QR_TOKEN_TTL_SECONDS` عمر QRهای جدید/Rotate‌شده را کنترل می‌کند و از `TABLE_SESSION_TTL_SECONDS` مستقل است.
- Rotate یا ابطال QR نشست فعال میز را باطل نمی‌کند؛ غیرفعال‌سازی خود میز این کار را انجام می‌دهد.
- Docker Demo از HTTP و `DJANGO_DEBUG=True` استفاده می‌کند و نباید عمومی شود.
- Schema تولیدشده OpenAPI (/api/schema/)، Swagger UI (/api/docs/) و ReDoc (/api/redoc/) فقط با `DJANGO_DEBUG=True` ثبت می‌شوند.
- لغو/Refund و انقضای خودکار پرداخت معلق، قابلیت اجرایی فعلی نیستند.
