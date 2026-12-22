# سامانه سفارش‌گیری رستوران مبتنی بر QR

یک سامانه وب برای مدیریت چرخه سفارش رستوران از مشاهده منو و شناسایی میز تا پرداخت، آماده‌سازی در آشپزخانه و تحویل توسط Service. این Repository شامل رابط مشتری، پنل عملیات کارکنان، پنل مدیریت و APIهای Backend است.

<sub>نسخه مستندشده: شاخه `main`، Commit `5876477`، تاریخ ۲۲ دسامبر ۲۰۲۶</sub>

**وضعیت محصول:** MVP با جریان اصلی مشتری و پنل مدیریت پیاده‌سازی‌شده؛ تست‌های خودکار و Build محلی موفق گزارش شده‌اند. آزمون دستی کامل، آزمون واقعی سرویس‌دهنده‌های بیرونی و Hardening برای Production هنوز لازم‌اند. این نسخه را نباید بدون آماده‌سازی امنیتی و عملیاتی روی اینترنت عمومی منتشر کرد.

[English README](README.md) · [فهرست مستندات فارسی](docs/README.fa.md)

## چه مسئله‌ای را حل می‌کند؟

سامانه فرآیند سفارش در محل رستوران را به یک جریان دیجیتال تبدیل می‌کند: مشتری منو را روی تلفن همراه می‌بیند، میز را با QR یا کد دستی شناسایی می‌کند، با شماره موبایل وارد می‌شود، سفارش خود را ثبت و پرداخت می‌کند و سپس وضعیت آماده‌سازی و تحویل در پنل‌های عملیاتی مدیریت می‌شود.

## قابلیت‌های اصلی

### تجربه مشتری

- مشاهده منوی عمومی و جزئیات غذا، مواد اولیه و افزودنی‌های مجاز
- ورود به میز از طریق QR یا شماره میز و کد دسترسی
- ورود با OTP شماره موبایل
- سبد خرید و انتخاب تعداد برای هر افزودنی
- Checkout با اعتبارسنجی سمت سرور و جلوگیری از درخواست تکراری
- پرداخت از طریق آداپتور زرین‌پال و تأیید سمت Backend
- تاریخچه و جزئیات سفارش‌های متعلق به مشتری

### عملیات رستوران

- صف Kitchen برای سفارش‌های پرداخت‌شده
- تغییر وضعیت آماده‌سازی هر آیتم
- صف Service برای سفارش‌های آماده
- ثبت تحویل نهایی، زمان و کاربر تحویل‌دهنده

### پنل مدیریت

- ورود مدیر با OTP و نقش `MANAGER`
- Dashboard عملیاتی
- مدیریت دسته‌بندی، غذا و افزودنی
- تنظیم قیمت افزودنی برای هر غذا به‌صورت مستقل
- مدیریت کارکنان `KITCHEN` و `SERVICE`
- مدیریت میز، کد دسترسی و چرخه عمر QR
- تنظیمات برند، تصویرها، اطلاعات تماس، ساعات کاری و پذیرش سفارش

## نقش‌ها

| نقش | مسئولیت |
|---|---|
| `CUSTOMER` | سفارش و مشاهده سفارش‌های خود |
| `KITCHEN` | آماده‌سازی سفارش و به‌روزرسانی وضعیت آیتم‌ها |
| `SERVICE` | تحویل سفارش‌های آماده |
| `MANAGER` | کنترل و مدیریت عملیات و تنظیمات رستوران |

نقش عملیاتی `staff_role` با مجوز `is_staff` در Django Admin متفاوت است.

## فناوری‌ها

| بخش | فناوری |
|---|---|
| زبان Backend | Python 3.13 |
| Backend | Django 5.2.20، Django REST Framework 3.18.3 |
| API Schema | drf-spectacular 0.30.0، OpenAPI، Swagger UI، ReDoc |
| Frontend | React 19.3، React Router 8.5، Vite 8.4 |
| پایگاه داده | PostgreSQL 17 |
| داده موقت و Rate Limit | Redis 8 |
| Web Server / Reverse Proxy | Nginx |
| اجرا و بسته‌بندی | Docker، Docker Compose، Gunicorn |
| پرداخت | ZarinPal REST API v4 adapter |
| پیامک | Kavenegar adapter؛ Demo با Console Provider |

نسخه دقیق بسته‌ها در `backend/requirements.txt` و `frontend/package-lock.json` ثبت شده است.

## اجرای سریع با Docker Compose

این روش برای اجرای محلی Demo است. پیش‌نیاز: Docker Engine/Desktop و Docker Compose v2.

```powershell
Copy-Item .env.docker.example .env.docker
```

فایل `.env.docker` را باز و برای `DJANGO_SECRET_KEY`، `JWT_SIGNING_KEY`، `OTP_DIGEST_SECRET`، `OTP_IDENTIFIER_SECRET` و `DB_PASSWORD` مقدارهای یکتا و قوی تنظیم کنید. سپس از ریشه Repository:

```powershell
docker compose --env-file .env.docker -f infra/docker/compose.yaml config
docker compose --env-file .env.docker -f infra/docker/compose.yaml up -d --build
docker compose --env-file .env.docker -f infra/docker/compose.yaml ps
```

برای داده نمایشی:

```powershell
docker compose --env-file .env.docker -f infra/docker/compose.yaml exec backend python manage.py seed_demo_data
```

برای منوی فارسی GAIA ROOTS:

```powershell
docker compose --env-file .env.docker -f infra/docker/compose.yaml exec backend python manage.py seed_gaia_roots_menu
docker compose --env-file .env.docker -f infra/docker/compose.yaml exec backend python manage.py seed_restaurant_profile
```

پورت نمونه Compose برابر `8080` است؛ محیط محلی پروژه می‌تواند `APP_PORT=8082` داشته باشد. آدرس نمونه محیط 8082: `http://localhost:8082/`.

راهنمای کامل: [اجرای Docker](docs/08-operations/docker-demo-runbook.fa.md).

## اجرای مستقیم بدون Docker

PostgreSQL و Redis باید مستقلاً نصب و اجرا شوند. در ریشه Repository:

```powershell
Copy-Item .env.example .env
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r backend\requirements.txt
Set-Location backend
python manage.py migrate
python manage.py runserver 127.0.0.1:8000
```

در Terminal دوم:

```powershell
Set-Location frontend
npm ci
npm run lint
npm run dev
```

Vite روی پورت `5137` اجرا می‌شود و `/api` و `/media` را به Django روی `127.0.0.1:8000` Proxy می‌کند.

راهنمای کامل: [اجرای مستقیم بدون Docker](docs/08-operations/local-development-runbook.fa.md).

## آدرس‌های مهم

| مورد | Docker محلی 8082 | اجرای مستقیم |
|---|---|---|
| Frontend | `http://localhost:8082/` | `http://127.0.0.1:5137/` |
| Django Admin | `http://localhost:8082/admin/` | `http://127.0.0.1:8000/admin/` |
| Swagger UI | `http://localhost:8082/api/docs/` | `http://127.0.0.1:8000/api/docs/` |
| ReDoc | `http://localhost:8082/api/redoc/` | `http://127.0.0.1:8000/api/redoc/` |
| OpenAPI | `http://localhost:8082/api/schema/` | `http://127.0.0.1:8000/api/schema/` |

Swagger، ReDoc و Schema فقط وقتی `DJANGO_DEBUG=True` است ثبت می‌شوند.

## اجرای تست‌ها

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

آخرین اعتبارسنجی گزارش‌شده روی Commit `5876477` شامل ۲۶۱ تست Backend موفق، نبود Migration جدید، صفر Error در OpenAPI، موفقیت Lint و Build و ساخت موفق Imageهای Docker بوده است. جزئیات و Warningهای باقی‌مانده در [وضعیت پیاده‌سازی](docs/02-requirements/implementation-status.fa.md) ثبت شده‌اند.

## محدودیت‌های شناخته‌شده

- گردش Cancellation و Refund وجود ندارد.
- انقضای خودکار پرداخت‌های معلق و آزادسازی خودکار منابع پیاده‌سازی نشده است.
- صفحه و API مدیریتی برای جست‌وجو/عملیات سفارش‌ها در پنل Manager وجود ندارد.
- CRUD کامل مواد اولیه در پنل React وجود ندارد؛ مدیریت مواد اولیه از Django Admin انجام می‌شود.
- تست End-to-End واقعی ZarinPal Sandbox و ارسال واقعی Kavenegar با Credential مقصد لازم است.
- تست کامل دستی فرم‌ها، دستگاه موبایل، اسکن QR و چاپ واقعی باید انجام شود.
- HTTPS، Backup/Restore، Monitoring، Logging/Retention و استقرار امن VPS هنوز نیازمند تکمیل‌اند.

## مستندات

- [فهرست راهنمای فارسی](docs/README.fa.md)
- [معرفی محصول و متن ارائه دانشگاهی](docs/10-portfolio/product-presentation.fa.md)
- [راهنمای فنی یکپارچه](docs/10-portfolio/technical-handbook.fa.md)
- [تاریخچه توسعه از Initial Commit تا نسخه فعلی](docs/10-portfolio/development-history.fa.md)
- [مرجع URLهای Backend](backend/VALID_URLS.md)
- [مرجع URLهای Frontend](frontend/VALID_URLS.md)
- [راهنمای ورود، OTP، نقش‌ها و API](docs/09-reference/authentication-and-api-usage.fa.md)
- [توضیح توابع View](docs/09-reference/view-function-reference.fa.md)
- [راه‌اندازی با Docker](docs/08-operations/docker-demo-runbook.fa.md)
- [راه‌اندازی مستقیم](docs/08-operations/local-development-runbook.fa.md)

---

این Repository یک MVP برای توسعه، Demo و آماده‌سازی Portfolio است و پیش از ارائه سرویس عمومی به بازبینی امنیت، آزمون عملیاتی و Deployment Hardening نیاز دارد.

## مجوز

این پروژه تحت مجوز [MIT](LICENSE) منتشر شده است.
