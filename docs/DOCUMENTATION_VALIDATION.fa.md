# گزارش اعتبارسنجی و همگام‌سازی مستندات

**مبنای منبع:** `main` در Commit `042ba36` (۲۰ دسامبر ۲۰۲۶)
**دامنه:** تطبیق ادعاهای مستندات با مدل‌ها، Permissionها، Viewها، URLها و Router موجود در همان Commit.

## یافته‌های تأییدشده در کد

- نقش‌های عملیاتی در `identity.User.staff_role` تعریف شده‌اند: `CUSTOMER`، `KITCHEN`، `SERVICE` و `MANAGER`.
- `IsKitchenStaff` دسترسی `KITCHEN` و `MANAGER` را می‌پذیرد؛ `IsServiceStaff` دسترسی `SERVICE` و `MANAGER` را می‌پذیرد. `is_staff` فقط مربوط به Django Admin است.
- آماده‌سازی آیتم‌ها در مسیر `QUEUED → IN_PREPARATION → READY` انجام می‌شود. سفارش زمانی READY می‌شود که همه آیتم‌ها READY باشند.
- فقط `SERVICE` و `MANAGER` می‌توانند سفارش پرداخت‌شده READY را تحویل‌شده ثبت کنند. `delivered_at`، `delivered_by` و `OrderActivity.ORDER_DELIVERED` ذخیره می‌شوند.
- `Ingredient` و `MenuItemIngredient` مدل‌های موجودند؛ API عمومی مواد اولیه فعال را برمی‌گرداند و `MenuItemDetailsPage` آن‌ها را با `IngredientAccordion` نمایش می‌دهد.
- مسیر عمومی پروفایل رستوران `GET /api/v1/restaurant/public-info/` ثبت شده است.
- مسیرهای `/staff/orders` و `/staff/service` در Router وجود دارند؛ مسیرهای `/management/...` همچنان Placeholder هستند.

## اصلاحات مستنداتی این بسته

- به‌روزرسانی Snapshot و راهنمای شروع مستندات فارسی/انگلیسی.
- همگام‌سازی معرفی محصول، Scope، Glossary، FR-036، BR-018 و UC-06 با گردش واقعی تحویل.
- اصلاح Implementation Status برای نمایش مواد اولیه در UI مشتری.
- اصلاح معماری، تفکیک ماژول‌ها، User Model و ADRهای مرتبط با نقش کارکنان.
- افزودن Ingredient، MenuItemIngredient و OrderActivity به مدل دامنه، ERD و Class Diagram.
- افزودن مسیر عمومی اطلاعات رستوران به API Outline.
- اصلاح وضعیت تاریخی نقشه P0–P9 و افزودن راهنمای انگلیسی مدل مواد اولیه.
- ترجمه واقعی `0007-custom-user-model.fa.md` که قبلاً محتوای انگلیسی داشت.
- بازتولید بخش Git history و SVG در README با refs محلی پس از دریافت Commit مبنا.

## اعتبارسنجی و محدودیت‌ها

این مرور، بررسی ایستای سورس و مسیرهای ثبت‌شده در Commit مبناست. این بسته تست‌های Backend یا Frontend را اجرا نمی‌کند و ادعای اجرای مجدد آن‌ها را ندارد. نتایج تست تاریخی که در Implementation Status ذکر شده‌اند باید با همان محدوده و زمان گزارش‌شده تفسیر شوند.

تراکنش واقعی ZarinPal Sandbox و ارسال واقعی Kavenegar همچنان به Credential و آزمون محیط مقصد نیاز دارند. Production hardening، HTTPS، تنظیم Cookieهای امن، Backup، Observability و پنل کامل مدیریت React نیز جزو قابلیت‌های تکمیل‌شده محسوب نمی‌شوند.

## اسنادی که عمداً بدون تغییر باقی می‌مانند

`workflows.en/fa.md`، `catalog-class-design.en/fa.md`، `staff-access-class-design.en/fa.md`، `notifications-class-design.en/fa.md`، راهنماهای QR و CI، راهنمای Docker فارسی، سناریوی Demo MVP و راهنمای Seed در این بازبینی مغایرت اجرایی قطعی نداشتند.
