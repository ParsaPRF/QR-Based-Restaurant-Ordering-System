# راهنمای اجرای مستقیم پروژه بدون Docker

**نسخه مرجع:** `main` / `5876477` / ۲۲ دسامبر ۲۰۲۶  
**مناسب برای:** توسعه‌دهنده‌ای که می‌خواهد Backend و Frontend را مستقیماً روی سیستم اجرا کند.

در این روش Docker استفاده نمی‌شود؛ اما PostgreSQL و Redis باید به‌صورت مستقل روی سیستم نصب و در حال اجرا باشند. این راهنما برای توسعه محلی است، نه استقرار عمومی Production.

## ۱. پیش‌نیازها

- Python 3.13
- Node.js 22 و npm
- PostgreSQL 17 یا نسخه سازگار
- Redis 8 یا نسخه سازگار
- Git

نسخه‌های دقیق وابستگی‌های Python در `backend/requirements.txt` و وابستگی‌های Frontend در `frontend/package-lock.json` تثبیت شده‌اند.

## ۲. دریافت Repository و ساخت Environment

از ریشه مخزن:

```powershell
Copy-Item .env.example .env
```

فایل `.env` را باز و این موارد را با مقدارهای تصادفی و محرمانه تنظیم کنید:

- `DJANGO_SECRET_KEY`
- `JWT_SIGNING_KEY`
- `OTP_DIGEST_SECRET`
- `OTP_IDENTIFIER_SECRET`
- `DB_PASSWORD`

برای تولید مقدار تصادفی از Python استفاده کنید:

```powershell
python -c "import secrets; [print(secrets.token_urlsafe(48)) for _ in range(5)]"
```

خروجی پنج خطی را به‌ترتیب در متغیرهای بالا قرار دهید. فایل `.env` واقعی نباید Commit یا برای دیگران ارسال شود.

## ۳. تنظیم PostgreSQL

در PostgreSQL یک Database و یک User برای برنامه ایجاد کنید. مقادیر باید با `DB_NAME`، `DB_USER` و `DB_PASSWORD` در `.env` یکسان باشند.

نمونه با `psql`؛ مقدار رمز نمونه را با مقدار واقعی خود جایگزین کنید:

```sql
CREATE USER restaurant_app WITH PASSWORD 'replace-with-a-strong-password';
CREATE DATABASE restaurant_qr_dev OWNER restaurant_app;
```

تنظیمات نمونه `.env.example` از Host برابر `127.0.0.1` و Port برابر `5432` استفاده می‌کند.

## ۴. اجرای Redis

Redis را به‌عنوان سرویس محلی اجرا کنید. مقدار نمونه `REDIS_URL` در `.env.example` برابر `redis://127.0.0.1:6379/0` است.

برای احراز هویت، OTP و Rate Limit اتصال Redis لازم است. در صورت قطع Redis، درخواست OTP به‌صورت Fail-Closed رد می‌شود و نباید سرویس را در وضعیت بدون Rate Limit در دسترس قرار داد.

## ۵. نصب و اجرای Backend

از ریشه Repository:

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r backend\requirements.txt
```

سپس:

```powershell
Set-Location backend
python manage.py check
python manage.py migrate
python manage.py runserver 127.0.0.1:8000
```

Backend روی `http://127.0.0.1:8000` در دسترس خواهد بود. برای اجرای این فرمان‌ها باید PostgreSQL و Redis از قبل قابل دسترسی باشند و مقادیر `.env` درست باشند.

## ۶. ساخت داده آزمایشی

در Terminal جداگانه، از ریشه Repository و با همان Virtual Environment:

```powershell
Set-Location backend
python manage.py seed_demo_data
```

این فرمان داده Demo تکرارپذیر شامل چهار دسته، دوازده غذای نمونه، پنج AddOn، هشت میز، کد دسترسی آزمایشی میزها (`123456`) و تنظیم پذیرش سفارش را ایجاد یا به‌روزرسانی می‌کند. این کد فقط برای Demo است و نباید در محیط واقعی استفاده شود.

برای افزودن منوی فارسی برند GAIA ROOTS:

```powershell
python manage.py seed_gaia_roots_menu
python manage.py seed_restaurant_profile
```

دستورهای Seed برای داده نمایشی‌اند؛ قبل از اجرای مجدد روی دیتابیس واقعی، اثر Update آن‌ها را بررسی کنید. اطلاعات تماس و قیمت‌های داخل Seed نمونه و نمایشی‌اند.

برای ورود به پنل Django Admin، یک Superuser بسازید:

```powershell
python manage.py createsuperuser
```

نکته: `is_staff` و `is_superuser` مجوزهای Django Admin هستند؛ برای ورود به پنل React مدیریت، حساب باید `staff_role=MANAGER` نیز داشته باشد. نقش عملیاتی را از یک مسیر مورداعتماد در Django Admin/فرایند Bootstrap تنظیم کنید. API مدیریت کارکنان فقط `KITCHEN` و `SERVICE` را ایجاد می‌کند و برای ایجاد Manager نیست.

## ۷. اجرای Frontend با Vite

در Terminal دوم، از ریشه Repository:

```powershell
Set-Location frontend
npm ci
npm run lint
npm run dev
```

پیکربندی فعلی Vite پورت `5137` را با `strictPort` استفاده می‌کند و مسیرهای `/api` و `/media` را به Django روی `127.0.0.1:8000` Proxy می‌کند.

نشانی Frontend:

```text
http://127.0.0.1:5137/
```

مقادیر `FRONTEND_BASE_URL`، `CORS_ALLOWED_ORIGINS` و `CSRF_TRUSTED_ORIGINS` در `.env` باید با Origin واقعی Frontend هماهنگ باشند. نمونه اصلاح‌شده پروژه از `http://127.0.0.1:5137` استفاده می‌کند.

## ۸. آدرس‌های توسعه

| سرویس | آدرس |
|---|---|
| React/Vite | `http://127.0.0.1:5137/` |
| Django | `http://127.0.0.1:8000/` |
| API Base | `http://127.0.0.1:8000/api/v1/` |
| Swagger UI | `http://127.0.0.1:8000/api/docs/` |
| ReDoc | `http://127.0.0.1:8000/api/redoc/` |
| OpenAPI Schema | `http://127.0.0.1:8000/api/schema/` |
| Django Admin | `http://127.0.0.1:8000/admin/` |

Swagger، ReDoc و Schema فقط در `DJANGO_DEBUG=True` ثبت می‌شوند.

## ۹. اجرای تست‌ها

Backend:

```powershell
Set-Location backend
python manage.py test
python manage.py makemigrations --check --dry-run
python manage.py spectacular --validate
```

Frontend:

```powershell
Set-Location frontend
npm run lint
npm run build
```

## ۱۰. تفاوت اجرای مستقیم با Docker

| مورد | اجرای مستقیم | Docker Compose |
|---|---|---|
| Frontend | Vite dev server، پورت `5137` | Nginx، پورت Host از `APP_PORT` |
| Backend | Django `runserver` روی `8000` | Gunicorn روی `8000` داخل شبکه Compose |
| API Proxy | Vite proxy | Nginx reverse proxy |
| PostgreSQL | سرویس نصب‌شده روی Host | Container و Volume مستقل |
| Redis | سرویس نصب‌شده روی Host | Container داخلی شبکه Compose |
| Migration | فرمان دستی | در شروع Container Backend اجرا می‌شود |
| هدف | توسعه و Debug | Demo یکپارچه محلی |

## ۱۱. ملاحظات مهم

- اجرای مستقیم بدون TLS و با `DJANGO_DEBUG=True` برای اینترنت عمومی مناسب نیست.
- مقدار واقعی Secretها را در `.env` نگه دارید و هیچ‌گاه داخل Git قرار ندهید.
- Callback پرداخت برای دسترسی واقعی درگاه باید از محیط ارائه‌دهنده پرداخت قابل دسترسی باشد؛ اجرای صرفاً محلی ممکن است برای آزمون کامل Callback کافی نباشد.
- `SMS_PROVIDER=console` پیامک واقعی نمی‌فرستد؛ OTP در خروجی Backend ثبت می‌شود. برای Kavenegar به Credential و Template معتبر نیاز است.
- Nginx در اجرای مستقیم استفاده نمی‌شود؛ Nginx فقط در مسیر Docker Frontend قرار دارد.
