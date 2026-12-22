# نمای کلی معماری — پیاده‌سازی فعلی

**نسخه مرجع:** `main` / `5876477` / ۲۲ دسامبر ۲۰۲۶

## سبک معماری

Backend به‌صورت **Modular Monolith** پیاده‌سازی شده است: یک برنامه Django با چند App دامنه‌ای، یک استقرار Backend و PostgreSQL مشترک. این Appها Microservice مستقل نیستند. Frontend یک برنامه React مستقل است که در Compose Demo توسط Nginx ارائه می‌شود.

## اجزای Runtime

| مؤلفه | فناوری | مسئولیت |
|---|---|---|
| UI | React 19 + React Router 8 | صفحات مشتری، Staff و Management |
| Dev Server / Bundler | Vite 8 | توسعه محلی، Proxy `/api` و `/media` و تولید Build |
| Reverse Proxy / Static Server | Nginx 1.30 | سرو React، Proxy `/api/` و `/admin/`، سرو Static و Media |
| WSGI Server | Gunicorn 27 | اجرای Django در Container Backend |
| Backend | Python 3.13، Django 5.2.20، DRF 3.18.3 | API، قواعد دامنه، احراز هویت، Permission و پردازش درخواست |
| API Schema | drf-spectacular 0.30 | تولید OpenAPI، Swagger UI و ReDoc در Debug |
| Persistent Database | PostgreSQL 17.12 | ذخیره داده‌های دائمی دامنه |
| Temporary Store | Redis 8.6.10 | OTP و Rate Limit موقت |
| Runtime Packaging | Docker Compose | اجرای db، redis، backend و frontend |

## مسیر درخواست در Docker

```text
Browser / Mobile
       | HTTP
       v
Nginx (Frontend Container)
  |-- /api/ ----------------------> backend:8000 (Gunicorn -> Django/DRF)
  |-- /admin/ --------------------> backend:8000 (Django Admin)
  |-- /static/ و /media/ ---------> Docker Volumes
  |-- سایر مسیرها ----------------> React index.html (SPA fallback)

Django / DRF <--------------------> PostgreSQL (داده پایدار)
       |
       +--------------------------> Redis (OTP و Rate Limit موقت)
```

## مسیر درخواست در اجرای مستقیم

در اجرای توسعه مستقیم، Vite روی `127.0.0.1:5137` اجرا می‌شود. درخواست‌های `/api` و `/media` از طریق `vite.config.js` به Django روی `127.0.0.1:8000` Proxy می‌شوند. در این حالت Nginx و Gunicorn Container اجرا نمی‌شوند؛ Django `runserver` و Vite Dev Server اجرا می‌شوند. PostgreSQL و Redis باید به‌صورت مستقل روی میزبان در دسترس باشند.

## Appهای Backend

| App | مسئولیت |
|---|---|
| `identity` | User سفارشی، نقش‌های CUSTOMER/KITCHEN/SERVICE/MANAGER، Token Version و Permission پایه |
| `customer_auth` | CSRF، OTP، SMS، Redis Rate Limit، صدور/تمدید/ابطال JWT و Logout |
| `catalog` | Category، MenuItem، AddOn، MenuItemAddon، Ingredient و منوی عمومی |
| `tables` | RestaurantTable، QR token، کد دسترسی و TableSession |
| `restaurant_settings` | اطلاعات عمومی و تنظیمات رستوران و API مدیریتی آن |
| `orders` | Checkout، سفارش مشتری، Kitchen، Service و فعالیت‌های سفارش |
| `payments` | Payment، PaymentAttempt و اتصال به ZarinPal |
| `management` | داشبورد و Serializerهای API مدیریتی؛ داده‌ها در Appهای Domain مالک خود باقی می‌مانند |

## مرزهای داده و امنیت

- PostgreSQL منبع اصلی داده‌های دائمی است.
- Redis در Demo برای وضعیت موقت استفاده می‌شود و Persistence آن خاموش است.
- Token خام QR و TableSession به‌صورت متن خام در دیتابیس نگهداری نمی‌شود؛ Digest ذخیره می‌شود.
- Access JWT در حافظه Frontend نگهداری می‌شود؛ Refresh Token در Cookie از نوع HttpOnly قرار دارد.
- قیمت، موجودی، مالکیت سفارش و Verify پرداخت در Backend کنترل می‌شود.
- `staff_role` دامنه عملیاتی است و با `is_staff` و `is_superuser` جنگو تفاوت دارد.

## چرخه‌های اصلی

### ورود و احراز هویت

ابتدا CSRF دریافت می‌شود، سپس OTP درخواست و تأیید می‌شود. بعد از تأیید، Access JWT صادر و Refresh Cookie تنظیم می‌شود. Refresh با Rotation/Blacklist همراه است؛ Logout نشست فعلی و Logout-all تمام نشست‌ها را باطل می‌کند.

### نشست میز

QR یا ورود دستی میز، TableSession ایجاد می‌کند. Token خام به Frontend داده می‌شود و Digest آن ذخیره می‌شود. Header `X-Table-Session` در درخواست‌های مرتبط با میز ارسال می‌شود. اعتبار QR و اعتبار TableSession دو تنظیم جدا هستند.

### Checkout، پرداخت و آماده‌سازی

Checkout قیمت‌ها و وضعیت‌های جاری را سمت Backend اعتبارسنجی می‌کند و با `Idempotency-Key` از تکرار ناخواسته جلوگیری می‌کند. پس از Verify موفق پرداخت، سفارش وارد صف Kitchen می‌شود. Kitchen آیتم‌ها را آماده می‌کند و Service تحویل نهایی را ثبت می‌کند.

## Nginx و پیکربندی فعلی

فایل `frontend/nginx.conf` مسیرهای `/api/` و `/admin/` را به `backend:8000` هدایت می‌کند، `/static/` و `/media/` را از Volume می‌خواند و برای سایر Routeها به `index.html` fallback می‌کند. پیکربندی فعلی HTTP و Demo محلی است و فایل TLS/Certificate ندارد.

## محدودیت‌های شناخته‌شده

- Compose فعلی Production deployment نیست؛ TLS، `DEBUG=False`، Cookieهای Secure، دامنه‌ها و Hardening لازم‌اند.
- Redis Persistence ندارد و داده‌های موقت پس از Restart باقی نمی‌مانند.
- سیاست Backup/Restore، Monitoring، Alerting و Log Retention برای Production باید تکمیل شود.
- سرویس پیامک واقعی و پرداخت Sandbox/Production به Credential و آزمون محیط مقصد نیاز دارند.
- پنل مدیریتی سفارش‌ها، CRUD مواد اولیه در React، Cancellation/Refund و پاک‌سازی خودکار Payment معلق تکمیل نشده‌اند.
