# اجرای نسخه دمو با Docker Compose

این Compose برای اجرای دمو روی سیستم محلی و با HTTP طراحی شده است؛ تنظیمات فعلی Production با HTTPS نیست.

## ۱. ساخت فایل تنظیمات Docker

از ریشه مخزن:

```powershell
Copy-Item .env.docker.example .env.docker
```

فایل `.env.docker` را باز کنید و این مقادیر را با مقادیر تصادفی و قوی جایگزین کنید:

- `DJANGO_SECRET_KEY`
- `JWT_SIGNING_KEY`
- `OTP_DIGEST_SECRET`
- `OTP_IDENTIFIER_SECRET`
- `DB_PASSWORD`

برای تولید ۵ مقدار تصادفی در PowerShell (به‌ترتیب برای پنج متغیر بالا):

```powershell
python -c "import secrets; [print(secrets.token_urlsafe(48)) for _ in range(5)]"
```

`SMS_PROVIDER=console` را برای دمو نگه دارید. در این حالت OTP واقعی ارسال نمی‌شود و کد در لاگ Backend چاپ می‌شود. برای استفاده از کاوه‌نگار باید Provider و تنظیمات حساب تأییدشده را جداگانه پیکربندی کنید.

برای پرداخت آزمایشی، `ZARINPAL_SANDBOX=True` بماند و `ZARINPAL_MERCHANT_ID` را با شناسه معتبر Sandbox خودتان پر کنید. مقدار خالی باعث می‌شود درخواست پرداخت با خطای تنظیم‌نشدن Merchant ID متوقف شود.

## ۲. اعتبارسنجی و اجرای Compose

```powershell
docker compose --env-file .env.docker -f infra/docker/compose.yaml config
docker compose --env-file .env.docker -f infra/docker/compose.yaml up -d --build
```

وضعیت سرویس‌ها:

```powershell
docker compose --env-file .env.docker -f infra/docker/compose.yaml ps
```

لاگ Backend و مشاهده OTP:

```powershell
docker compose --env-file .env.docker -f infra/docker/compose.yaml logs -f backend
```

## ۳. داده‌های آزمایشی

بعد از Healthy شدن Backend:

```powershell
docker compose --env-file .env.docker -f infra/docker/compose.yaml exec backend python manage.py seed_demo_data
```

Seed قابل تکرار است و Category، Addon، MenuItem، ارتباط افزودنی‌ها، میزها و تنظیمات رستوران را در PostgreSQL ایجاد یا به‌روزرسانی می‌کند.

- میزها: `1` تا `8`
- کد ورود آزمایشی میزها: `123456`
- سفارش‌گیری: فعال
- ساعات کاری: تمام روز، منطقه زمانی `Asia/Tehran`
- مشتری آزمایشی یا سفارش/پرداخت ساختگی ایجاد نمی‌شود.
- تصاویر غذا خالی می‌مانند؛ تصاویر را از پنل مدیریت بارگذاری کنید.

ساخت کاربر مدیر:

```powershell
docker compose --env-file .env.docker -f infra/docker/compose.yaml exec backend python manage.py createsuperuser
```

### ایجاد حساب‌های عملیاتی کارکنان

در Django Admin و بخش Users، برای هر کارمند شماره تلفن، نام، نام خانوادگی و `staff_role` را ثبت کنید. مقادیر معتبر `KITCHEN`، `SERVICE` و `MANAGER` هستند. حساب باید Active باشد. `is_staff` فقط دسترسی به Django Admin را کنترل می‌کند و برای استفاده از صفحات عملیاتی لازم نیست. کارمند از `/staff/login` با OTP وارد می‌شود. جزئیات سناریوی کامل در [راهنمای Demo MVP](mvp-demo-runbook.fa.md) آمده است.


## ۴. آدرس‌ها

- Frontend: <http://localhost:8080>
- Django Admin: <http://localhost:8080/admin/>
- PostgreSQL از میزبان: `127.0.0.1:5434`

پورت `8080` مقدار پیش‌فرض است و با متغیر `APP_PORT` در `.env.docker` تغییر می‌کند؛ در محیط محلی این پروژه اگر `APP_PORT=8082` تنظیم شده باشد، Frontend و Django Admin از `http://localhost:8082/` و `http://localhost:8082/admin/` در دسترس‌اند.

Nginx مسیرهای `/api/` و `/admin/` را به Django می‌فرستد و `/static/` و `/media/` را از Volumeهای مشترک ارائه می‌کند. Callback پرداخت از همان Host و Port عمومی مرورگر ساخته می‌شود.

## ۵. Volumeها و پاک‌سازی

Volumeهای پایدار:

- `postgres_data`: اطلاعات PostgreSQL و داده‌های Seed
- `media_data`: تصاویر آپلودی منو
- `static_data`: فایل‌های جمع‌آوری‌شده Django Admin

توقف سرویس‌ها بدون حذف اطلاعات:

```powershell
docker compose --env-file .env.docker -f infra/docker/compose.yaml down
```

از `down -v` استفاده نکنید، مگر اینکه عمداً بخواهید Volumeها و تمام داده‌های دیتابیس و تصاویر را حذف کنید.

Redis با Image نسخه‌بندی‌شده `redis:8.6.10-alpine` و عمداً بدون Volume و با persistence خاموش اجرا می‌شود؛ OTPها و محدودیت‌های موقت پس از راه‌اندازی مجدد Redis باقی نمی‌مانند.

## محدودیت امنیتی مهم

این پیکربندی برای Demo محلی است و `DJANGO_DEBUG=True` را جهت کارکرد Cookie احراز هویت روی HTTP محلی استفاده می‌کند. آن را مستقیماً روی اینترنت یا محیط Production منتشر نکنید. برای Production باید HTTPS، `DJANGO_DEBUG=False`، Cookieهای Secure، تنظیمات HSTS و دامنه‌های واقعی و قابل اعتماد تنظیم شوند.
