# راهبرد Docker (Docker Strategy)

## ۱. هدف

Docker Compose محیط محلی و قابل تکرار MVP را برای معماری Modular Monolith فراهم می‌کند. این فایل پایگاه داده، Redis موقت، Backend جنگو و Frontend ساخته‌شده React را اجرا می‌کند. پیکربندی فعلی برای توسعه و Demo است و مشخصات استقرار Production محسوب نمی‌شود.

## ۲. ساختار فعلی Compose

فایل فعال Compose برابر `infra/docker/compose.yaml` است و چهار سرویس تعریف می‌کند:

| سرویس | Image / Build | مسئولیت | نحوه دسترسی شبکه |
|---|---|---|---|
| `db` | `postgres:17.12-alpine` | پایگاه داده پایدار PostgreSQL | Port میزبان به‌صورت پیش‌فرض `127.0.0.1:5434` و Port داخل Container برابر `5432` |
| `redis` | `redis:8.6.10-alpine` | وضعیت موقت OTP و شمارنده‌های Rate Limit | فقط شبکه داخلی Compose؛ بدون انتشار Port روی میزبان |
| `backend` | `backend/Dockerfile` با Image به نام `qr-restaurant-backend:local` | اجرای Django، DRF، پنل Admin، API، Migration و جمع‌آوری Static | Port `8000` در شبکه Compose در دسترس است و روی میزبان منتشر نمی‌شود |
| `frontend` | `frontend/Dockerfile` با Image به نام `qr-restaurant-frontend:local` | Build برنامه React و ارائه آن با Nginx | Port میزبان به‌صورت پیش‌فرض `127.0.0.1:8080` به Port `80` داخل Container متصل است |

Backend تا سالم‌شدن PostgreSQL و Redis منتظر می‌ماند. Frontend نیز تا موفق‌شدن Health Check مربوط به Backend راه‌اندازی نمی‌شود. در این Compose، Redis مستقیماً روی میزبان Port منتشر نمی‌کند.

## ۳. داده‌های پایدار و موقت

در Compose سه Volume نام‌گذاری‌شده وجود دارد:

- `postgres_data` داده‌های PostgreSQL را به‌صورت پایدار نگهداری می‌کند.
- `media_data` فایل‌های Media آپلودشده را نگهداری می‌کند و Frontend آن را فقط به‌صورت Read-only دریافت می‌کند.
- `static_data` فایل‌های Static جمع‌آوری‌شده Django را نگهداری می‌کند و Frontend آن را فقط به‌صورت Read-only دریافت می‌کند.

Redis عمداً با غیرفعال‌بودن RDB Snapshot و AOF اجرا می‌شود. کاربرد آن نگهداری موقت Challengeهای احراز هویت و وضعیت Rate Limiting است، نه اطلاعات دائمی کسب‌وکار. Restart یا ساخت مجدد Redis می‌تواند Challengeهای فعال OTP را از بین ببرد و شمارنده‌های موقت Rate Limit را Reset کند.

## ۴. محیط اجرا و پیکربندی شبکه

- متغیرهای محیطی Backend از فایل `.env.docker` به Container منتقل می‌شوند.
- مقداردهی متغیرهای Compose از Environment خود Shell یا فایل `.env` مربوط به Compose نیز انجام می‌شود. به‌طور مشخص، `FRONTEND_BASE_URL` به Backend منتقل می‌شود و مقدار پیش‌فرض آن `http://localhost:8080` است.
- متغیر `APP_PORT` Port میزبان Frontend را تعیین می‌کند؛ `DOCKER_DB_PORT` نیز Port میزبان PostgreSQL را مشخص می‌کند.
- هر دو Port منتشرشده در حالت پیش‌فرض به `127.0.0.1` متصل‌اند و فقط از همان میزبان قابل دسترسی هستند.
- URL قرارگرفته در QR میز باید از دستگاه مشتری قابل دسترسی باشد. برای اسکن با گوشی، `FRONTEND_BASE_URL` را روی آدرس LAN یا عمومی قابل دسترسی تنظیم کنید و Binding مربوط به Port Frontend را از حالت Loopback به رابط شبکه مناسب و محدودشده تغییر دهید. Firewall میزبان را نیز تنظیم کنید. اگر URL شامل `localhost` باشد، بازکردن آن در گوشی به خود گوشی اشاره می‌کند.
- پس از تغییر Base URL، QR جدید تولید کنید تا URL رمزگذاری‌شده داخل تصویر با آدرس جدید هماهنگ شود.

فایل‌های `.env` و `.env.docker` و Credentialهای واقعی نباید Commit شوند. فایل‌های نمونه فقط باید Placeholder داشته باشند. در این پیکربندی Demo، PostgreSQL، Redis یا Django Admin را مستقیماً روی اینترنت عمومی منتشر نکنید.

## ۵. بازسازی Imageهای برنامه

Dockerfile مربوط به Backend، پوشه `backend/` را داخل Image کپی می‌کند و وابستگی‌ها را از `backend/requirements.txt` نصب می‌کند. سرویس Backend در Compose، Source پروژه را به‌صورت Bind Mount دریافت نمی‌کند. بنابراین هرگونه تغییر در کد Backend، Templateهای Admin یا وابستگی‌ها به Rebuild کردن Image و ایجاد مجدد Container نیاز دارد؛ Restart کردن Container قدیمی کافی نیست.

برای Rebuild کردن Backend، از ریشه مخزن اجرا کنید:

```powershell
docker compose -f infra/docker/compose.yaml up -d --build backend
```

Frontend نیز داخل Image ساخته می‌شود. پس از تغییر کد یا تنظیمات Build آن، Image مربوط به Frontend را Rebuild کنید:

```powershell
docker compose -f infra/docker/compose.yaml up -d --build frontend
```

فرمان شروع Backend ابتدا Migrationها را اجرا و Staticها را جمع‌آوری می‌کند و سپس Gunicorn را اجرا می‌کند. بعد از Rebuild، Logها و Health Status سرویس را بررسی کنید.

## ۶. قواعد Redis و OTP

Redis برای وضعیت موقت Challengeهای OTP و Rate Limiting استفاده می‌شود. جریان OTP از داده موقت با عمر محدود، بررسی مبتنی بر Digest، Cooldown و عملیات اتمیک محدودسازی نرخ استفاده می‌کند. مقدار خام OTP و توکن خام QR یا TableSession نباید در Logها یا ذخیره‌سازی دائمی قرار بگیرد.

اگر Redis در دسترس نباشد، جریان OTP با خطای کنترل‌شده متوقف می‌شود؛ PostgreSQL جایگزین وضعیت موقت OTP نیست. Redis در حال حاضر به‌عنوان Celery Broker انتخاب نشده است. سرویس‌های `celery-worker` و `celery-beat` نیز در Compose فعلی وجود ندارند و بدون اثبات نیاز واقعی Background Job و ثبت تصمیم معماری مستقل نباید اضافه شوند.

## ۷. دستورهای عملیاتی

این دستورها را از ریشه مخزن اجرا کنید:

```powershell
docker compose -f infra/docker/compose.yaml ps
docker compose -f infra/docker/compose.yaml logs --tail=100 backend
docker compose -f infra/docker/compose.yaml logs --tail=100 frontend
```

برای تولید، دانلود و Rotate کردن QR و بررسی دسترسی از دستگاه مشتری، [راهنمای عملیات QR میز](table-qr-admin-runbook.fa.md) را دنبال کنید.

## ۸. مرز Production

Compose فعلی برای توسعه محلی و Demo در نظر گرفته شده است. محیط Production به بررسی مستقل معماری شبکه، TLS، مدیریت Secretها، Backup/Restore پایگاه داده، کنترل دسترسی و پایش Redis، تنظیمات امنیتی برنامه و فرایند Deploy/Rollback نیاز دارد.
