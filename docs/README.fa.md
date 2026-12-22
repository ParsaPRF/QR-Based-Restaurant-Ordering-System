# فهرست مستندات سامانه سفارش‌گیری رستوران مبتنی بر QR

**Snapshot مستندات:** شاخه `main`، Commit `5876477`، تاریخ ۲۲ دسامبر ۲۰۲۶.

این پوشه از اسناد محصول، نیازمندی، معماری، مدل‌سازی، طراحی سیستم، تصمیم‌های معماری، عملیات، مرجع پیاده‌سازی و بسته Portfolio تشکیل شده است. برای جلوگیری از تناقض، وضعیت قابلیت‌ها باید بر اساس Snapshot و کد فعلی خوانده شود، نه تاریخچه مستندات قدیمی.

## از کجا شروع کنم؟

| مخاطب | مسیر پیشنهادی |
|---|---|
| استاد دانشگاه / کارفرما | `10-portfolio/product-presentation.fa.md` |
| توسعه‌دهنده تازه‌وارد | ابتدا `10-portfolio/technical-handbook.fa.md`، سپس معماری و Runbookها |
| توسعه‌دهنده Backend | `backend/VALID_URLS.md`، `09-reference/authentication-and-api-usage.fa.md` و `09-reference/view-function-reference.fa.md` |
| توسعه‌دهنده Frontend | `frontend/VALID_URLS.md` و `04-architecture/project-structure.fa.md` |
| مسئول اجرا | Runbook Docker یا راهنمای اجرای مستقیم |
| ارزیاب تست | `02-requirements/implementation-status.fa.md` و `08-operations/ci-runbook.fa.md` |

## اسناد محصول و نیازمندی

| سند | کاربرد |
|---|---|
| [معرفی محصول](01-project/overview.fa.md) | مسئله، مخاطبان و اهداف |
| [محدوده MVP](01-project/scope-and-mvp.fa.md) | محدوده فعلی و موارد خارج از محدوده |
| [واژه‌نامه](01-project/glossary.fa.md) | معانی اصطلاحات سامانه |
| [نیازمندی‌ها](02-requirements/README.fa.md) | راهنمای FR، BR و NFR |
| [وضعیت پیاده‌سازی](02-requirements/implementation-status.fa.md) | وضعیت نسخه فعلی، تست‌ها و محدودیت‌ها |

## معماری و طراحی

| سند | کاربرد |
|---|---|
| [نمای کلی معماری](04-architecture/architecture-overview.fa.md) | مرزبندی Frontend، Backend و سرویس‌ها |
| [ساختار پروژه](04-architecture/project-structure.fa.md) | مسئولیت پوشه‌ها و ماژول‌ها |
| [تفکیک ماژول‌ها](04-architecture/module-decomposition.fa.md) | مرزهای Modular Monolith |
| [پیکربندی Backend](04-architecture/backend-configuration.fa.md) | تنظیمات و متغیرهای محیطی |
| [تصمیم‌های فناوری](04-architecture/technology-decisions.fa.md) | انتخاب‌های فنی |
| [مدل کاربر](04-architecture/user-model.fa.md) | User و نقش‌ها |
| [طرح API](06-system-design/api-outline.fa.md) | مسیرهای Runtime و OpenAPI |
| [گردش‌کارها](06-system-design/workflows.fa.md) | مسیرهای اصلی اجرای کسب‌وکار |
| [طرح پنل مدیریت](06-system-design/management-panel-design.fa.md) | صفحه‌ها، دسترسی‌ها و مرزهای پنل |
| [ERD](05-modeling/erd.fa.md) | روابط اصلی داده |
| [مدل دامنه](05-modeling/domain-model.fa.md) | اشیای دامنه و مسئولیت‌ها |
| [طراحی کلاس‌های مدیریت](05-modeling/management-class-design.fa.md) | کلاس‌ها و همکاری ماژول مدیریت |

## مرجع پیاده‌سازی و API

| سند | کاربرد |
|---|---|
| [Backend Valid URLs](../backend/VALID_URLS.md) | تمام Routeهای ثبت‌شده Backend و نقش‌های مجاز |
| [Frontend Valid URLs](../frontend/VALID_URLS.md) | تمام Routeهای React و صفحه‌های نقش‌محور |
| [راهنمای احراز هویت و API](09-reference/authentication-and-api-usage.fa.md) | CSRF، OTP، JWT، Refresh Cookie، Table Session و Checkout |
| [مرجع توابع View](09-reference/view-function-reference.fa.md) | توضیح Handlerها و توابع View در Django |

## راهنمای عملیات و اجرا

| سند | کاربرد |
|---|---|
| [Docker Demo Runbook](08-operations/docker-demo-runbook.fa.md) | اجرای محلی با Docker Compose |
| [اجرای مستقیم بدون Docker](08-operations/local-development-runbook.fa.md) | نصب Python/Node و اجرای سرویس‌ها روی Host |
| [راهبرد Docker](08-operations/docker-strategy.fa.md) | نقش Containerها و شبکه |
| [راهنمای QR](08-operations/table-qr-admin-runbook.fa.md) | مدیریت میز و QR |
| [راهنمای CI و تست](08-operations/ci-runbook.fa.md) | تست Backend و Frontend |
| [راهنمای Git](08-operations/git-workflow.fa.md) | Branch، اعتبارسنجی و Commit |
| [راهنمای Catalog](08-operations/catalog-admin-guide.fa.md) | داده‌های مواد اولیه و تنظیمات Django Admin |

## بسته Portfolio و PDF

| سند | کاربرد |
|---|---|
| [راهنمای بسته Portfolio](10-portfolio/README.fa.md) | نحوه استفاده از خروجی‌ها و قرارداد اعتبار |
| [معرفی محصول و متن ارائه دانشگاهی](10-portfolio/product-presentation.fa.md) | نسخه غیر فنی برای دانشگاه و کارفرما |
| [راهنمای فنی یکپارچه](10-portfolio/technical-handbook.fa.md) | معماری، اتصال سرویس‌ها، API، نصب، تست و Viewها |
| [تاریخچه توسعه](10-portfolio/development-history.fa.md) | روند توسعه از Initial Commit تا Commit فعلی |
| `10-portfolio/pdf/QR_Restaurant_Product_Presentation_FA.pdf` | PDF معرفی محصول |
| `10-portfolio/pdf/QR_Restaurant_Technical_Handbook_FA.pdf` | PDF مستندات فنی |

## قرارداد نسخه‌بندی و اعتبار

- `main` / `5876477` مبنای این Snapshot است.
- فایل‌های `*.fa.md` نسخه فارسی مرجع این بسته‌اند.
- `backend/VALID_URLS.md` و `frontend/VALID_URLS.md` باید با Routeهای کد همگام بمانند.
- تست‌های گزارش‌شده در مستند وضعیت، نتیجه آخرین اجرای محلی کاربر هستند؛ بازکردن ZIP به‌تنهایی به معنای اجرای مجدد تست‌ها نیست.
- نسخه Docker نمونه برای HTTP و Debug محلی است و Production-ready نیست.
- اعداد، قیمت‌ها، شماره‌ها و آدرس‌های Seed فقط برای Demo هستند.
