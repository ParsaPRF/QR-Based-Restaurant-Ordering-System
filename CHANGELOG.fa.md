# تاریخچه تغییرات (Changelog)

## [Unreleased] - 2026-12-17

### Added
- افزودن ماتریس وضعیت پیاده‌سازی برای تفکیک قابلیت موجود از نیازمندی طراحی‌شده یا اجرا‌نشده.
- افزودن مرجع مسیرهای واقعی API، راهنمای اجرای Demo و Workflow خودکار CI برای Backend و Frontend.

### Changed
- هماهنگ‌سازی README فارسی، معماری، API، مدل‌سازی، ADRها و راهنماهای عملیاتی با کد Branch اصلی در Commit `0c7c699`.
- مستندسازی JWT، Refresh Cookie، CSRF، چرخش و ابطال Token، سیاست OTP و چرخه عمر TableSession.
- ثبت وضعیت واقعی اتصال زرین‌پال و Provider پیامک؛ تنظیم Demo همچنان Console است و آزمون واقعی Provider ادعا نمی‌شود.
- شفاف‌سازی اینکه لغو سفارش، Refund، نقش‌های تفصیلی کارکنان و انقضای خودکار پرداخت معلق هنوز پیاده‌سازی نشده‌اند.
- حذف دستورالعمل‌های قدیمی مبتنی بر Patch و فهرست ثابت Branchها.

### نکته اعتبارسنجی
- این به‌روزرسانی بر اساس بررسی کد مخزن در Commit `0c7c6998cbb9588c9b9e874bf375dbf84e5d4ac6` تهیه شده است.
- اجرای تست کامل Runtime و تراکنش واقعی Sandbox زرین‌پال/Kavenegar باید در محیط توسعه انجام شود؛ این Changelog ادعای اجرای آن‌ها را ندارد.

## [0.4.0-financial-design] - 2026-12-04

### Added
- تثبیت تومان به‌عنوان واحد مرجع داخلی و استفاده از Decimal.
- تعریف مرز Gateway Adapter و قرارداد مبلغ/واحد Provider در PaymentAttempt.
- تثبیت طراحی Refund کامل برای MVP.

## [Documentation package - 2026-12-22] - مستندسازی نسخه ادغام‌شده

- همگام‌سازی README فارسی، فهرست docs و وضعیت Implementation با Commit `5876477`.
- تکمیل مرجع URLهای Backend و Frontend و افزودن APIهای مستقل AddOn در Management.
- اصلاح توضیح رابطه `MenuItemAddon` و قیمت اختصاصی افزودنی برای هر غذا.
- افزودن راهنمای اجرای مستقیم بدون Docker.
- افزودن راهنمای ورود OTP، CSRF، JWT، Refresh Cookie، Table Session و نقش‌ها.
- افزودن مرجع توابع و Handlerهای View.
- ثبت تاریخچه توسعه از Initial Commit تا Merge نهایی.
- افزودن متن معرفی محصول، متن ارائه دانشگاهی و دو PDF فارسی.
- اصلاح Originهای نمونه `.env.example` با پورت واقعی Vite یعنی `5137`.
