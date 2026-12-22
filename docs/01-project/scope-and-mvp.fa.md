# محدوده پروژه و MVP

**Snapshot:** `main@5876477` - ۲۲ دسامبر ۲۰۲۶

## محدوده محصول

MVP یک جریان سفارش‌گیری حضوری مبتنی بر QR است: منوی عمومی، شناسایی میز، حساب مشتری OTP، سبد خرید، Checkout/پرداخت، پیگیری سفارش، آماده‌سازی Kitchen، تحویل Service و پنل مدیریت برای Catalog، AddOn، Staff، Tables/QR و Restaurant Settings.

## قابلیت‌های پیاده‌سازی‌شده

- منوی عمومی و جزئیات غذا، مواد اولیه فعال و افزودنی‌های مجاز.
- شناسایی میز از QR یا ورود دستی و ایجاد TableSession.
- حساب مشتری با OTP، Access/Refresh و قابلیت بازیابی نشست.
- Cart با انتخاب چند افزودنی و تعداد مستقل هر AddOn.
- اعتبارسنجی قیمت و دسترسی سمت Backend، Snapshot قیمت و Idempotency در Checkout.
- درخواست پرداخت و Verify سمت سرور از طریق Adapter زرین‌پال.
- تاریخچه و جزئیات سفارش مشتری.
- صف سفارش‌های پرداخت‌شده، وضعیت آیتم‌های Kitchen و ثبت تحویل Service.
- نقش‌های CUSTOMER، KITCHEN، SERVICE و MANAGER با Permissionهای Backend.
- پنل React مدیریت شامل Dashboard، Catalog، AddOn، Staff، Tables/QR و Settings.

## قابلیت‌های ناقص یا خارج از محدوده

- صفحه و API مدیریتی سفارش‌ها در `/management/orders` وجود ندارد.
- CRUD کامل مواد اولیه از پنل React ارائه نشده؛ Django Admin مسیر فعلی مدیریت است.
- درخواست لغو سفارش و چرخه Refund وجود ندارد.
- انقضا و تطبیق خودکار پرداخت‌های معلق کامل نشده است.
- تاریخچه مستقل اعلان‌ها و پیامک آماده‌شدن سفارش وجود ندارد.
- Delivery، رزرو میز، Inventory، وفاداری مشتری، Multi-branch و Service Fee در MVP نیستند.

## محدودیت بلوغ استقرار

Docker Compose فعلی برای Demo محلی HTTP و Debug است و Production deployment محسوب نمی‌شود. آزمون دستی کامل UI، آزمون واقعی Kavenegar/ZarinPal، TLS، Backup/Restore، Monitoring، سیاست Retention و Hardening استقرار باقی مانده‌اند.

برای وضعیت دقیق هر مورد به [Implementation Status](../02-requirements/implementation-status.fa.md) مراجعه کنید.
