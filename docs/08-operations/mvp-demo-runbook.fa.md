# راهنمای Patch تکمیل MVP

این Patch برای نسخه `eb4c5d7232d6746d1246b9632b2e6f190e9dc49d` از شاخه `main` ساخته شده است.

## قابلیت‌های اضافه‌شده

- اتصال Backend به REST API v4 زرین‌پال با پشتیبانی Sandbox و Production از طریق تنظیمات.
- ساخت PaymentAttempt، ثبت Authority و Verify سمت سرور؛ برگشت مرورگر به‌تنهایی پرداخت را موفق نمی‌کند.
- تبدیل مبلغ داخلی تومان به ریال در مرز درگاه (ضریب ۱۰).
- انتقال Order به صف آشپزخانه فقط بعد از Verify موفق زرین‌پال (کدهای ۱۰۰ و ۱۰۱).
- تاریخچه و جزئیات سفارش مشتری.
- وضعیت مستقل `OrderItem` و API صف آشپزخانه با دسترسی `is_staff`.
- صفحات Frontend برای Checkout، نتیجه پرداخت، سفارش‌های مشتری و آشپزخانه.
- تمدید Access Token از طریق Refresh Cookie برای صفحات پس از برگشت از درگاه.

## اعمال Patch

۱. ابتدا در ریشه پروژه یک Branch بساز و مطمئن شو Working Tree تمیز است:

```powershell
git switch main
git pull --ff-only origin main
git switch -c feature/mvp-completion
```

۲. فایل ZIP را در ریشه پروژه Extract کن. باید پوشه `qr-restaurant-mvp-patch` کنار `backend` و `frontend` قرار بگیرد.

۳. از ریشه پروژه اجرا کن:

```powershell
powershell -ExecutionPolicy Bypass -File .\qr-restaurant-mvp-patch\apply-patch.ps1
```

اسکریپت پیش از جایگزینی یا ویرایش فایل‌های موجود، از آن‌ها در `.patch-backups` نسخه پشتیبان می‌گیرد. Header جدید `Idempotency-Key` نیز به CORS مجاز اضافه می‌شود و وضعیت Order/Payment از فرم‌های Admin فقط‌خواندنی خواهد بود.

## تنظیم زرین‌پال Sandbox

در فایل `.env` ریشه پروژه این مقادیر را اضافه/بررسی کن. Merchant ID را از پنل Sandbox خودت بردار؛ آن را در Git یا گفتگو قرار نده:

```dotenv
ZARINPAL_SANDBOX=True
ZARINPAL_MERCHANT_ID=YOUR_SANDBOX_MERCHANT_ID
ZARINPAL_TIMEOUT_SECONDS=15
FRONTEND_BASE_URL=http://localhost:5173
```

اگر قبلاً از متغیرهای `MERCHANT` و `SANDBOX` استفاده می‌کردی، Backend جدید آن‌ها را به‌عنوان fallback می‌خواند؛ با این حال نام‌های جدید بالا را ترجیح بده.

Sandbox API v4:

- Request: `https://sandbox.zarinpal.com/pg/v4/payment/request.json`
- Verify: `https://sandbox.zarinpal.com/pg/v4/payment/verify.json`
- StartPay: `https://sandbox.zarinpal.com/pg/StartPay/{authority}`

مبالغ پروژه در تومان‌اند و به ریال تبدیل می‌شوند. کد `100` در Verify به معنی تأیید جدید و `101` به معنی تراکنش قبلاً تأییدشده است. هر دو فقط پس از Verify سمت سرور پذیرفته می‌شوند.

برای callback محلی، مرورگری که پرداخت را انجام می‌دهد باید بتواند به `http://127.0.0.1:8000` یا آدرسی که Backend روی آن اجرا می‌شود دسترسی داشته باشد. برای تست از دستگاه دیگر، باید Backend با URL عمومی/تونل در دسترس باشد و `FRONTEND_BASE_URL` و Callback بر همان مبنا تنظیم شوند.

## Migration و آزمون

از ریشه پروژه:

```powershell
python backend/manage.py check
python backend/manage.py makemigrations --check --dry-run
python backend/manage.py migrate --plan
python backend/manage.py migrate
python backend/manage.py test apps.orders apps.payments apps.restaurant_settings apps.customer_auth apps.tables apps.catalog --verbosity 1
```

سپس Frontend:

```powershell
cd frontend
npm run lint
npm run build
```

## ساخت حساب آشپزخانه

در Django Admin یک حساب کاربری موجود را باز کن و `is_staff=True` کن. سپس همان شماره را از مسیر `/staff/login` با OTP تأیید کن. حساب مشتری عادی به API آشپزخانه دسترسی ندارد.

## سناریوی پذیرش Sandbox

۱. در Django Admin یک Category، Food و در صورت نیاز Add-on بساز و یک Table فعال با QR یا کد دسترسی ایجاد کن.
۲. در Restaurant Settings گزینه `orders_enabled` را فعال کن و بازه ساعت کاری را طوری بگذار که زمان فعلی داخل آن باشد.
۳. Frontend را باز کن، منو را ببین، میز را با QR/کد دستی شناسایی کن و با شماره مشتری OTP بگیر.
۴. غذا را به سبد اضافه کن و Checkout را انجام بده؛ باید به صفحه Sandbox زرین‌پال هدایت شوی.
۵. پرداخت آزمایشی را کامل کن. فقط پس از callback و Verify موفق باید سفارش در `/staff/orders` نمایش داده شود.
۶. با حساب `is_staff` وضعیت هر آیتم را به `IN_PREPARATION` و سپس `READY` تغییر بده؛ سفارش پس از آماده‌شدن تمام آیتم‌ها `READY` می‌شود.
۷. با انتخاب «تحویل به مشتری» وضعیت سفارش `COMPLETED` می‌شود و مشتری تغییر وضعیت را در `/orders/{id}` می‌بیند.
۸. پرداخت را لغو کن و مطمئن شو سفارش وارد صف آشپزخانه نمی‌شود.

## محدودیت‌های باقی‌مانده

- این Patch جریان اصلی Demo را کامل می‌کند؛ Refund خودکار، درخواست/بررسی لغو، نقش‌های تفصیلی کارکنان، اعلان پیامکی سفارش، Deployment و تست واقعی روی حساب Sandbox همچنان نیاز به بررسی محیط مقصد دارند.
- `is_staff` دسترسی ساده MVP به صف آشپزخانه است، نه سیستم Role/Permission چندسطحی.
- برای Production باید دامنه و HTTPS واقعی، Callback عمومی و Merchant ID عملیاتی تنظیم شوند.
- قبل از تحویل، سناریوی پرداخت موفق و لغوشده را واقعاً در Sandbox اجرا کن؛ تست‌های Mock جای این آزمون واقعی را نمی‌گیرند.
