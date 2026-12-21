# پیکربندی Backend — وضعیت فعلی

## Runtime و وابستگی‌ها

| لایه | مقدار فعلی |
|---|---|
| Python | 3.13 (`python:3.13-slim` در Dockerfile) |
| Django | 5.2.20 |
| Django REST Framework | 3.18.3 |
| درایور PostgreSQL | psycopg 3.3.9 |
| Image دیتابیس | `postgres:17.12-alpine` |
| Redis Client / Image | redis-py 8.2.0 / `redis:8.6.10-alpine` |
| احراز هویت | SimpleJWT 5.5.1 همراه Authentication سفارشی با قابلیت Revocation |
| SDK پیامک | Kavenegar 1.1.2 |
| WSGI | Gunicorn 27.0.1 |

نسخه دقیق کتابخانه‌های Python در `backend/requirements.txt` و نسخه Imageهای Container در `infra/docker/compose.yaml` و Dockerfileها ثبت شده‌اند.

## ساختار Django

پروژه واقعی از `backend/config/` برای Settings، URL اصلی، ASGI و WSGI استفاده می‌کند. برنامه‌های دامنه‌ای در `backend/apps/` هستند. مقدار `AUTH_USER_MODEL` برابر `identity.User` است.

## فایل‌های Environment

- `.env.example`: قالب توسعه روی Host.
- `.env.docker.example`: قالب Demo با Docker؛ آن را به `.env.docker` که در Git Ignore شده کپی کن.
- Secret واقعی باید برای هر محیط منحصربه‌فرد باشد و نباید Commit شود.

تنظیمات امنیتی ضروری شامل `DJANGO_SECRET_KEY`، `JWT_SIGNING_KEY`، `OTP_DIGEST_SECRET` و `OTP_IDENTIFIER_SECRET` است. اطلاعات دیتابیس از `DB_*` و Redis از `REDIS_URL` و `REDIS_KEY_PREFIX` دریافت می‌شود.

## دیتابیس و Migration

PostgreSQL دیتابیس تنظیم‌شده پروژه است. Startup کانتینر Backend این دستورات را اجرا می‌کند:

```bash
python manage.py migrate --noinput
python manage.py collectstatic --noinput
```

Repository دارای Migrationهای اولیه و بعدی Appهای پیاده‌سازی‌شده است. برای بررسی تغییرات Schema:

```powershell
python backend/manage.py makemigrations --check --dry-run
```

## تنظیمات API و احراز هویت

- ریشه API: `/api/v1/`.
- Authentication پیش‌فرض DRF: `RevocationAwareJWTAuthentication`.
- Permission پیش‌فرض: `IsAuthenticated`.
- Endpoint عمومی در صورت نیاز Authentication/Permission را صریحاً Override می‌کند.
- Access JWT: ده دقیقه؛ Refresh JWT: هفت روز؛ Rotation و Blacklist فعال.
- CSRF و Cookie credentialed برای Customer Auth فعال‌اند.
- Originهای CORS و CSRF از Environment دریافت می‌شوند.

## OTP و SMS

سیاست OTP: شش رقم، TTL برابر ۱۲۰ ثانیه، پنج تلاش اعتبارسنجی، Cooldown برابر ۶۰ ثانیه، پنج درخواست برای هر شماره و ۵۰ درخواست برای هر IP در پنجره Fixed Window پانزده‌دقیقه‌ای. Lua Scriptهای Redis عملیات Rate Limit و Verify را اتمیک انجام می‌دهند. قطع Redis موجب توقف امن عملیات می‌شود.

`SMS_PROVIDER=console` فقط برای DEBUG محلی است و OTP را در Log Backend چاپ می‌کند. `SMS_PROVIDER=kavenegar` از SDK مربوط به Verify Lookup استفاده می‌کند و به `SMS_API_KEY` و `SMS_TEMPLATE_NAME` نیاز دارد؛ Timeout با `SMS_TIMEOUT` تنظیم می‌شود.

## تنظیمات میز و پرداخت

- مقدار پیش‌فرض `TABLE_SESSION_TTL_SECONDS` برابر ۱۴۴۰۰ ثانیه (۴ ساعت) است و مدت عمر نشست میز را کنترل می‌کند.
- مقدار پیش‌فرض `TABLE_QR_TOKEN_TTL_SECONDS` برابر ۲۵۹۲۰۰۰ ثانیه (۳۰ روز) است؛ مقدار آن باید بزرگ‌تر از صفر باشد و عمر QRهای تازه صادرشده یا Rotate‌شده را کنترل می‌کند. این مقدار مستقل از عمر نشست میز است. تغییر این تنظیم، تاریخ انقضای QRهایی را که قبلاً در دیتابیس ذخیره شده‌اند بازنویسی نمی‌کند.
- Migration با نام `tables.0002_restauranttable_qr_token_expires_at` زمان انقضا را اضافه می‌کند و برای QRهای موجود هنگام اجرای Migration، بر اساس TTL همان زمان تاریخ انقضا تعیین می‌کند.
- تنظیمات Rate Limit میز با پیشوند `TABLE_ACCESS_*` هستند.
- تنظیمات زرین‌پال شامل `ZARINPAL_SANDBOX`، `ZARINPAL_MERCHANT_ID`، `ZARINPAL_TIMEOUT_SECONDS`، URL اختیاری API و URL شروع پرداخت است.
- مبالغ داخلی تومان صحیح و Decimal هستند؛ آداپتور پرداخت مبلغ را برای زرین‌پال به ریال تبدیل می‌کند (۱۰ ریال برای هر تومان).

## مرز امنیتی

Docker Demo از HTTP و `DJANGO_DEBUG=True` استفاده می‌کند؛ آن را مستقیماً در اینترنت منتشر نکن. Production به HTTPS، Cookie امن، `DEBUG=False`، Host/Origin معتبر، Callback عمومی، مدیریت Secret، Backup، Monitoring و بازبینی امنیتی/عملیاتی نیاز دارد.
