# راهنمای فنی یکپارچه سامانه سفارش‌گیری رستوران

**Snapshot:** شاخه `main`، Commit `5876477`، تاریخ ۲۲ دسامبر ۲۰۲۶  
**نوع معماری:** Modular Monolith با Frontend مستقل  
**مخاطب:** توسعه‌دهنده تازه‌وارد، ارزیاب فنی و مسئول نگهداری

## راهنمای مطالعه

این کتابچه از شناخت محصول و معماری شروع می‌کند، سپس به ساختار مخزن، نقش‌ها، احراز هویت و چرخه‌های دامنه می‌رسد و در پایان مرجع API، توابع View، راه‌اندازی، تست و تاریخچه توسعه را ارائه می‌کند. منبع مرجع Routeها دو فایل `backend/VALID_URLS.md` و `frontend/VALID_URLS.md` است؛ این فایل‌ها از URL configuration و Router در Snapshot فعلی استخراج شده‌اند.

**محدوده اعتبار:** محتوای این راهنما بر اساس سورس Snapshot ارسالی و نتایج تستی است که کاربر برای Commit نهایی گزارش کرده است. تست‌ها در این بررسی مجدداً اجرا نشده‌اند. همه ادعاهای مربوط به سرویس بیرونی یا Production باید با محدودیت‌های ذکرشده خوانده شوند.

## ۱. معرفی سیستم

سامانه، یک محصول وب سفارش‌گیری مبتنی بر QR برای رستوران است. جریان مشتری از شناسایی میز و مشاهده منو تا OTP، Checkout و پرداخت ادامه می‌یابد. سفارش تنها پس از Verify موفق پرداخت سمت Backend وارد صف Kitchen می‌شود. Kitchen وضعیت آیتم‌ها را آماده می‌کند و Service تحویل نهایی را ثبت می‌کند. Manager از رابط `/management` بخش‌های کاتالوگ، افزودنی‌ها، کارکنان، میزها/QR و تنظیمات را اداره می‌کند.

در Snapshot فعلی، کد Backend و Frontend در یک Repository قرار دارند. Backend یک Modular Monolith است؛ Django Appها در یک Deployment و یک Database اجرا می‌شوند و Microservice مستقل نیستند.

## ۲. فناوری‌ها و نقش هرکدام

| فناوری | نسخه ثبت‌شده در Snapshot | نقش |
|---|---|---|
| Python | 3.13 (Docker base) | زبان Backend |
| Django | 5.2.20 | چارچوب اصلی Backend، ORM و مدیریت |
| Django REST Framework | 3.18.3 | ساخت APIهای HTTP/JSON و Serializerها |
| drf-spectacular | 0.30.0 | تولید OpenAPI Schema و Swagger/ReDoc |
| SimpleJWT | 5.5.1 | Access/Refresh JWT و چرخه Token |
| React / ReactDOM | 19.3.1 | رابط کاربری مبتنی بر Component |
| React Router | 8.5.4 | مسیریابی صفحه‌ها |
| Vite | 8.x (محدوده package manifest) | Dev Server و Build Frontend |
| PostgreSQL | 17.12 Alpine در Compose | منبع داده پایدار |
| Redis | 8.6.10 Alpine در Compose | داده موقت OTP و Rate Limit |
| Gunicorn | 27.0.1 | اجرای WSGI Backend در Container |
| Nginx | 1.30.9 Alpine در Image Frontend | Static Server و Reverse Proxy در Docker |
| Docker Compose | Compose specification | اجرای چهار سرویس در محیط Demo |
| Kavenegar | Adapter در Backend | Provider پیامک؛ در Demo از Console استفاده می‌شود |
| ZarinPal | REST API v4 adapter | درگاه پرداخت؛ آزمون Sandbox واقعی نیازمند Credential است |

نسخه دقیق پکیج‌های Python در `backend/requirements.txt` و نسخه‌های دقیق Frontend در `frontend/package-lock.json` ثبت شده‌اند. مقدارهای جدول برای معرفی سطح وابستگی‌ها هستند؛ هنگام نصب از فایل‌های Lock و Requirements استفاده کنید.

## ۳. نمای معماری و مسیر درخواست

```text
Browser / Mobile
      |
      v
React 19 + React Router (Vite در توسعه)
      |
      |  درخواست HTTP / JSON به /api/v1/
      v
Nginx (Docker Runtime)
      |-- /api/  --------------------> Gunicorn -> Django + DRF
      |-- /admin/ -------------------> Django Admin
      |-- /static/ و /media/ -------> Volumeهای مشترک
      |-- سایر مسیرها --------------> index.html (React Router)
                                           |
                        +------------------+------------------+
                        |                                     |
                        v                                     v
                   PostgreSQL                              Redis
                داده‌های دائمی                     OTP و Rate Limit موقت
```

### ۳.۱ React و Vite

React مسئول نمایش صفحه‌ها، فرم‌ها، وضعیت رابط کاربری و هدایت کاربر میان Routeهاست. در توسعه مستقیم، Vite روی `127.0.0.1:5137` اجرا می‌شود و مسیرهای `/api` و `/media` را به Django روی `127.0.0.1:8000` Proxy می‌کند. در Docker، Frontend با Nginx ارائه می‌شود و Vite Dev Server در Runtime نهایی حضور ندارد.

### ۳.۲ Nginx

`frontend/nginx.conf` این رفتارها را تعریف می‌کند:

- `/api/` به `http://backend:8000` Proxy می‌شود.
- `/admin/` و `/admin` به Django هدایت می‌شوند؛ `/admin` به `/admin/` Redirect می‌شود.
- `/static/` و `/media/` از مسیرهای Volume مشترک سرو می‌شوند.
- درخواست‌های دیگر با `try_files` به `index.html` می‌رسند تا Refresh مستقیم مسیرهای React Router کار کند.
- حداکثر اندازه بدنه درخواست `20m` تعریف شده است.

Nginx در اجرای مستقیم بدون Docker استفاده نمی‌شود؛ در آن حالت Vite Proxy را انجام می‌دهد.

### ۳.۳ Django و DRF

Django مسئول مدل داده، قواعد دامنه، احراز هویت، اعتبارسنجی و مجوزهاست. DRF درخواست‌های API را به View و Serializer می‌سپارد. Backend قیمت، دسترسی، مالکیت سفارش و اعتبار پرداخت را مرجع نهایی تعیین می‌کند؛ Frontend نباید منبع حقیقت قیمت یا وضعیت سفارش باشد.

### ۳.۴ PostgreSQL و Redis

PostgreSQL داده‌های دائمی مانند کاربران، غذاها، میزها، سفارش‌ها و پرداخت‌ها را ذخیره می‌کند. Redis برای وضعیت موقت مانند OTP و Rate Limit استفاده می‌شود. Redis در Compose فعلی عمداً با Persistence خاموش اجرا می‌شود؛ Restart آن ممکن است OTPهای فعال و شمارنده‌های موقت را از بین ببرد.

### ۳.۵ Docker Compose

Compose چهار Service تعریف می‌کند: `db`، `redis`، `backend` و `frontend`. `backend` پس از سالم‌شدن DB و Redis شروع می‌شود؛ `frontend` نیز به Healthcheck Backend وابسته است. Volumeهای `postgres_data`، `media_data` و `static_data` برای داده PostgreSQL، فایل‌های آپلودی و Static Django استفاده می‌شوند.

## ۴. ساختار Repository

```text
.
├── backend/
│   ├── apps/
│   │   ├── identity/              # User سفارشی و نقش‌ها/Permission پایه
│   │   ├── customer_auth/         # OTP، SMS، CSRF، JWT و Logout
│   │   ├── catalog/               # Category، MenuItem، AddOn و Ingredient
│   │   ├── tables/                # RestaurantTable، QR و TableSession
│   │   ├── restaurant_settings/   # تنظیمات و اطلاعات عمومی رستوران
│   │   ├── orders/                # Checkout، Order و عملیات Kitchen/Service
│   │   ├── payments/              # Payment و اتصال درگاه
│   │   └── management/            # Dashboard و Serializerهای مدیریتی
│   ├── config/                    # Settings، Root URL و تنظیمات Django
│   ├── tests/                     # تست‌های یکپارچه/مشترک
│   ├── manage.py
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── src/app/                   # Router و ساختار اصلی برنامه
│   ├── src/features/              # قابلیت‌ها بر اساس حوزه محصول
│   ├── src/shared/                # اجزای مشترک
│   ├── vite.config.js
│   ├── nginx.conf
│   └── Dockerfile
├── infra/docker/compose.yaml
├── docs/
├── .env.example
└── .env.docker.example
```

### ۴.۱ مالکیت Django Appها

| App | مسئولیت |
|---|---|
| `identity` | User سفارشی مبتنی بر شماره تلفن، `staff_role`، Token Version و Permissionهای هویت |
| `customer_auth` | CSRF، درخواست و تأیید OTP، Provider پیامک، Redis Rate Limit، Refresh و Logout |
| `catalog` | Category، MenuItem، AddOn، MenuItemAddon، Ingredient و MenuItemIngredient؛ منوی عمومی |
| `tables` | RestaurantTable، QR token، کد دسترسی و TableSession |
| `restaurant_settings` | تنظیمات تک‌نمونه، ساعت کاری، منطقه زمانی، وضعیت سفارش‌گیری و Public Info |
| `orders` | Order، OrderItem، AddOn Snapshot، Checkout، صف Kitchen، تحویل Service و OrderActivity |
| `payments` | Payment، PaymentAttempt و Adapter درگاه |
| `management` | داشبورد مدیریتی و Serializerهای API مدیریتی؛ مدل‌های حوزه‌ای در Appهای مالک خود باقی می‌مانند |

این ساختار Modular Monolith است؛ وجود چند App به معنای Microservice بودن آن‌ها نیست.

### ۴.۲ ساختار Frontend

- `app`: Router و Layoutهای ریشه.
- `features/authentication`: ورود و وضعیت احراز هویت.
- `features/catalog`: نمایش منو، جزئیات غذا و اطلاعات کاتالوگ.
- `features/customer`: ورود به میز و قابلیت‌های اختصاصی مشتری.
- `features/cart` و `features/checkout`: سبد و ثبت سفارش.
- `features/orders`: تاریخچه و جزئیات سفارش.
- `features/staff`: صفحات Kitchen و Service و Layout کارکنان.
- `features/management`: داشبورد و صفحه‌های مدیریت.
- `shared`: اجزا، ابزارها، API client و کد مشترک.

فهرست دقیق Routeها در `frontend/VALID_URLS.md` است.

## ۵. نقش‌ها و کنترل دسترسی

| نقش عملیاتی | رابط اصلی | قابلیت‌ها |
|---|---|---|
| `CUSTOMER` | `/`، `/login`، `/cart`، `/checkout`، `/orders` | منو، نشست میز، Checkout و مشاهده سفارش‌های خود |
| `KITCHEN` | `/staff/orders` | صف سفارش‌های پرداخت‌شده و وضعیت آماده‌سازی آیتم‌ها |
| `SERVICE` | `/staff/service` | سفارش‌های آماده و ثبت تحویل نهایی |
| `MANAGER` | `/management` و زیرمسیرها | داشبورد، کاتالوگ، AddOn، Staff، Tables/QR و Settings |

`staff_role` نقش دامنه‌ای محصول است و با فیلدهای Django مانند `is_staff` و `is_superuser` یکی نیست. `is_staff` و `is_superuser` برای Django Admin کاربرد دارند. Backend برای عملیات مدیریتی Permission مستقل `IsManager` را بررسی می‌کند؛ محافظ مسیر React به‌تنهایی کنترل امنیتی کافی نیست.

API مدیریت کارکنان فقط حساب‌های `KITCHEN` و `SERVICE` را ایجاد می‌کند. ایجاد `MANAGER` باید از مسیر مورداعتماد Provision انجام شود. API مدیریت اجازه تبدیل حساب `CUSTOMER` به Staff را نمی‌دهد.

## ۶. احراز هویت و ورود

### ۶.۱ OTP

- شماره تلفن با قالب E.164 ارسال می‌شود؛ در نمونه داخلی از پیش‌شماره `+98` استفاده شده است.
- OTP شش رقم ASCII است.
- اعتبار OTP برابر ۱۲۰ ثانیه است.
- حداکثر پنج تلاش برای بررسی OTP وجود دارد.
- فاصله ارسال مجدد ۶۰ ثانیه است.
- محدودیت درخواست بر اساس تلفن ۵ درخواست در ۱۵ دقیقه و بر اساس IP برابر ۵۰ درخواست در ۱۵ دقیقه گزارش شده است.
- در Demo، `SMS_PROVIDER=console` است و OTP واقعی پیامک نمی‌شود؛ کد در Log Backend ظاهر می‌شود.

### ۶.۲ توالی درخواست ورود

۱. Frontend درخواست `GET /api/v1/customer-auth/csrf/` را می‌فرستد و CSRF Cookie/Token می‌گیرد.  
۲. درخواست `POST /api/v1/customer-auth/otp/request/` با `phone_number` و Header `X-CSRFToken` ارسال می‌شود.  
۳. کاربر OTP را دریافت می‌کند؛ در Demo باید Log Backend بررسی شود.  
۴. Frontend درخواست `POST /api/v1/customer-auth/otp/verify/` با `phone_number` و `otp` و CSRF می‌فرستد.  
۵. Backend OTP را اعتبارسنجی می‌کند و Access JWT را در Response و Refresh Token را در Cookie HttpOnly قرار می‌دهد.  
۶. Frontend از Access Token برای درخواست‌های محافظت‌شده استفاده می‌کند. Refresh Cookie در درخواست تمدید ارسال می‌شود.

### ۶.۳ Access و Refresh

- Access Token کوتاه‌عمر و در تنظیم فعلی ۱۰ دقیقه است؛ Frontend آن را در حافظه نگه می‌دارد.
- Refresh Token در Cookie با نام `refresh_token`، HttpOnly و SameSite=Lax ذخیره می‌شود؛ عمر فعلی ۷ روز است.
- Refresh Cookie برای مسیر `/api/v1/customer-auth/` تعریف شده و Rotation/Blacklist در چرخه تمدید استفاده می‌شود.
- درخواست Refresh و Logout باید با CSRF موردنیاز ارسال شوند.
- Logout نشست جاری را باطل می‌کند؛ Logout-all با افزایش `token_version` همه نشست‌های قبلی کاربر را نامعتبر می‌کند.
- تغییر نقش یا فعال‌بودن کارمند نیز با Token Version می‌تواند نشست‌های قبلی را بی‌اعتبار کند.

### ۶.۴ ورود Staff و Manager

صفحه `/staff/login` از همان جریان OTP استفاده می‌کند. صفحه `/management/login` همین سازوکار را با نقش مورد انتظار `MANAGER` به‌کار می‌برد. پس از ورود، `GET /api/v1/customer-auth/staff/me/` پروفایل و نقش عملیاتی را برمی‌گرداند. حساب `CUSTOMER` در این endpoint پاسخ 403 می‌گیرد. جزئیات و مثال درخواست‌ها در `docs/09-reference/authentication-and-api-usage.fa.md` است.

## ۷. چرخه عمر میز و QR

- QR token با مولد امن ساخته می‌شود؛ مقدار خام آن به کاربر/Frontend داده می‌شود و Digest آن ذخیره می‌شود.
- اعتبار پیش‌فرض QR در تنظیمات فعلی ۲۵۹۲۰۰۰ ثانیه (۳۰ روز) است.
- `TableSession` اعتبار جداگانه ۱۴۴۰۰ ثانیه (۴ ساعت) دارد.
- پس از Resolve کردن QR یا تأیید دستی میز، نشست میز ایجاد می‌شود.
- Token نشست در Header به نام `X-Table-Session` ارسال می‌شود؛ در Frontend فعلی در `sessionStorage` نگهداری می‌شود.
- پس از OTP موفق، مشتری به نشست میز متصل می‌شود.
- Rotate/Revoke توکن QR به‌تنهایی نشست‌های فعال قبلی را باطل نمی‌کند؛ غیرفعال‌سازی میز نشست‌های فعال را Revoke می‌کند.

## ۸. Checkout، پرداخت و عملیات سفارش

### ۸.۱ Checkout

در Checkout، Backend هویت مشتری، TableSession فعال، پذیرش سفارش، زمان کار رستوران، موجودبودن غذاها و قیمت‌های جاری را بررسی می‌کند. Frontend قیمت نهایی را تعیین نمی‌کند. درخواست Checkout به `X-Table-Session` و `Idempotency-Key` نیاز دارد تا درخواست تکراری کنترل شود. در حالت تعطیلی سفارش‌گیری یا تعارض Idempotency پاسخ‌های 409 ممکن است برگردند.

### ۸.۲ قیمت افزودنی‌ها

`Addon` موجودیت قابل استفاده مجدد است، اما قیمت به رابطه `MenuItemAddon.price` تعلق دارد. بنابراین همان AddOn می‌تواند در دو غذا قیمت متفاوت داشته باشد. داده ورودی مدیریتی غذا از فیلد `addon_links` استفاده می‌کند؛ نمایش `addons` در Serializer صرفاً خواندنی است. حذف ارتباط قدیمی به‌صورت غیرفعال‌کردن Link انجام می‌شود تا تاریخچه سفارش‌های قبلی حفظ شود.

### ۸.۳ پرداخت

Backend Payment و PaymentAttempt را ایجاد می‌کند و درخواست را از Adapter درگاه می‌فرستد. پاسخ Callback نهایی به‌تنهایی دلیل موفقیت نیست؛ Backend باید پرداخت را از سمت درگاه Verify کند. فقط Verify موفق، پرداخت را SUCCESS و سفارش را وارد صف QUEUED می‌کند. وضعیت UNKNOWN به معنی نیاز به تطبیق/بررسی قبل از تلاش مجدد است.

### ۸.۴ Kitchen و Service

Kitchen آیتم‌ها را از `QUEUED` به `IN_PREPARATION` و سپس `READY` می‌برد. وقتی همه آیتم‌ها آماده باشند سفارش برای Service قابل مشاهده می‌شود. Service یا Manager پس از تحویل، سفارش را COMPLETED می‌کند و زمان، تحویل‌دهنده و رویداد فعالیت را ثبت می‌کند.

## ۹. Swagger و OpenAPI

در محیط Debug این آدرس‌ها ثبت می‌شوند:

| ابزار | مسیر |
|---|---|
| OpenAPI Schema | `/api/schema/` |
| Swagger UI | `/api/docs/` |
| ReDoc | `/api/redoc/` |

در Docker محلی با پورت 8082 به‌ترتیب `http://localhost:8082/api/schema/`، `http://localhost:8082/api/docs/` و `http://localhost:8082/api/redoc/` هستند. در اجرای مستقیم، Host برابر `http://127.0.0.1:8000` است.

روش استفاده: ابتدا CSRF و OTP را از مسیرهای Authentication انجام دهید، Access JWT را برای endpointهای محافظت‌شده در Authorize/درخواست Bearer قرار دهید، و در endpointهای نیازمند TableSession Header `X-Table-Session` را هم اضافه کنید. Refresh Cookie و CSRF باید در درخواست‌های مرتبط پشتیبانی شوند. Swagger صرفاً رابط آزمایش و مشاهده قرارداد API است و جایگزین آزمون دسترسی نقش‌ها نیست.

**محدودیت:** Schema، Swagger و ReDoc در Root URL فقط وقتی `DJANGO_DEBUG=True` است ثبت می‌شوند؛ در استقرار Production نباید فرض کرد این مسیرها عمومی در دسترس‌اند.

## ۱۰. مرجع URLها و توابع View

مرجع کامل Routeهای Backend با HTTP Method، دسترسی و کاربرد در `backend/VALID_URLS.md` قرار دارد. Routeهای Frontend و نقش‌های مجاز در `frontend/VALID_URLS.md` قرار دارند. این دو سند را در PDF فنی به‌عنوان ضمیمه‌های کامل قرار می‌دهیم.

توضیح تابع‌ها و متدهای View در `docs/09-reference/view-function-reference.fa.md` ثبت شده است. برای هر Handler، مسئولیت، ورودی، Permission، Serializer، ارتباط با Model/Service، مراحل اجرا و Response/Error توضیح داده شده است. برای فهم دقیق کد، این سند باید در کنار فایل‌های View و Serializer مطالعه شود؛ توضیح مستند جایگزین قرارداد واقعی کد نیست.

## ۱۱. راه‌اندازی با Docker

این پیکربندی برای Demo محلی است، نه Production. پیش‌نیاز Docker Engine/Desktop و Compose v2 است.

```powershell
Copy-Item .env.docker.example .env.docker
```

در `.env.docker` برای `DJANGO_SECRET_KEY`، `JWT_SIGNING_KEY`، `OTP_DIGEST_SECRET`، `OTP_IDENTIFIER_SECRET` و `DB_PASSWORD` مقادیر تصادفی و محرمانه تنظیم کنید. سپس از ریشه مخزن:

```powershell
docker compose --env-file .env.docker -f infra/docker/compose.yaml config
docker compose --env-file .env.docker -f infra/docker/compose.yaml up -d --build
docker compose --env-file .env.docker -f infra/docker/compose.yaml ps
```

برای داده Demo:

```powershell
docker compose --env-file .env.docker -f infra/docker/compose.yaml exec backend python manage.py seed_demo_data
```

برای افزودن داده نمایشی GAIA ROOTS:

```powershell
docker compose --env-file .env.docker -f infra/docker/compose.yaml exec backend python manage.py seed_gaia_roots_menu
docker compose --env-file .env.docker -f infra/docker/compose.yaml exec backend python manage.py seed_restaurant_profile
```

Compose نمونه از `APP_PORT=8080` استفاده می‌کند؛ در محیط محلی پروژه می‌تواند روی `8082` تنظیم شود. Backend در Container Migration و collectstatic را پیش از Gunicorn انجام می‌دهد. برای جزئیات، Log، Volume، ساخت حساب Manager و محدودیت‌های امنیتی، `docs/08-operations/docker-demo-runbook.fa.md` را ببینید.

## ۱۲. راه‌اندازی مستقیم بدون Docker

در این روش Docker استفاده نمی‌شود اما PostgreSQL و Redis باید مستقلاً نصب و روشن باشند. Python 3.13 و Node.js 22 پیشنهاد شده‌اند. در ریشه Repository:

```powershell
Copy-Item .env.example .env
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r backend\requirements.txt
```

بعد از تنظیم `.env` و ایجاد DB:

```powershell
Set-Location backend
python manage.py check
python manage.py migrate
python manage.py runserver 127.0.0.1:8000
```

در Terminal جداگانه:

```powershell
Set-Location frontend
npm ci
npm run lint
npm run dev
```

Frontend روی `http://127.0.0.1:5137/` و Backend روی `http://127.0.0.1:8000/` اجرا می‌شود. جزئیات PostgreSQL، Redis، Secretها، Seed، Manager و Swagger در `docs/08-operations/local-development-runbook.fa.md` است.

## ۱۳. تست‌ها و وضعیت اعتبارسنجی

نتیجه‌های زیر آخرین اجرای گزارش‌شده کاربر روی `5876477` هستند؛ در این بررسی Snapshot تست‌ها دوباره اجرا نشده‌اند.

| بررسی | نتیجه گزارش‌شده |
|---|---|
| `python manage.py test` | ۲۶۱ تست، همه موفق (`OK`) |
| `python manage.py makemigrations --check --dry-run` | `No changes detected` |
| `python manage.py spectacular --validate` | صفر Error و یک Warning نام‌گذاری Enum در `staff_role` که به `StaffRole07eEnum` حل شده است |
| `npm run lint` | موفق |
| `npm run build` | موفق؛ Warning غیرمسدودکننده `INEFFECTIVE_DYNAMIC_IMPORT` در `tableService.js` |
| Docker Build | Imageهای Backend و Frontend ساخته شدند |
| Docker Compose | Backend Healthy، DB و Redis Healthy، Frontend Started |

**تفسیر:** موفقیت تست خودکار، Build و Container نشان می‌دهد بررسی‌های گزارش‌شده موفق بوده‌اند؛ اما این نتیجه جایگزین تست دستی مرورگر، آزمون واقعی پیامک/پرداخت، تست بازیابی Backup یا بررسی امنیت Deployment نیست.

### برنامه QA دستی باقی‌مانده

1. Customer Flow از ورود QR تا سفارش و پرداخت و تاریخچه.
2. همه فرم‌های Catalog و AddOn، شامل اتصال یک افزودنی با قیمت متفاوت به دو غذا.
3. مدیریت Staff و تست دسترسی نقش‌های مختلف.
4. فعال‌سازی، غیرفعال‌سازی، Rotate و Revoke میز و QR با موبایل واقعی.
5. تنظیمات رستوران، آپلود و حذف تصاویر و ساعت کاری.
6. Kitchen و Service با حساب مستقل و سفارش پرداخت‌شده.
7. Refresh/Logout، انقضای Token و خطاهای دسترسی.

## ۱۴. امنیت و محدودیت‌های فعلی

- فایل `.env` و `.env.docker` واقعی نباید Commit یا منتشر شوند.
- Compose فعلی برای Demo محلی HTTP و `DJANGO_DEBUG=True` است؛ مستقیماً روی اینترنت منتشر نشود.
- Production به TLS/HTTPS، `DEBUG=False`، Cookie Secure، دامنه‌های معتبر، تنظیم دقیق CORS/CSRF، مدیریت Secretها و سیاست اعتماد Proxy نیاز دارد.
- سیاست Backup/Restore و آزمون بازیابی، Monitoring/Alerting، Retention و مدیریت PII باید پیش از Production تعریف و آزمایش شوند.
- Redis در Compose فعلی Persistence ندارد و باید پیامدهای Restart آن شناخته شده باشد.
- ارسال واقعی Kavenegar به Credential و تنظیم Template معتبر نیاز دارد.
- تراکنش End-to-End زرین‌پال به Merchant ID و آزمون Sandbox واقعی نیاز دارد.
- پنل React مدیریت سفارش‌ها وجود ندارد؛ مدیریت CRUD مواد اولیه در React کامل نیست؛ Cancellation/Refund و پاک‌سازی خودکار پرداخت معلق تکمیل نشده‌اند.

## ۱۵. تصمیم درباره توسعه آینده

در این مرحله اولویت مناسب، تکمیل QA و Production hardening است؛ نه افزودن پنل بزرگ جدید مشتری. امکاناتی مانند پروفایل پیشرفته، سفارش مجدد، علاقه‌مندی، Loyalty و بازخورد زمانی ارزشمندند که نیاز واقعی محصول و مشتری هدف تأیید شده باشد.

## ۱۶. تاریخچه توسعه

تاریخچه این Snapshot از `Initial commit` در ۳ دسامبر ۲۰۲۶ تا Merge نهایی `5876477` در ۲۲ دسامبر ۲۰۲۶ را پوشش می‌دهد. روایت مرحله‌ای و Commitهای مسیر اصلی در `development-history.fa.md` آمده‌اند؛ ضمیمه کامل ۹۹ Commit در `commit-history-appendix.fa.md` است.

## ۱۷. راهنمای نگهداری مستندات

برای هر تغییر Route، فایل‌های Valid URLs را هم‌زمان اصلاح کنید. برای هر تغییر احراز هویت یا Permission، راهنمای Auth و نقش‌ها را بازبینی کنید. در تغییر View، مرجع توابع View را به‌روزرسانی کنید. در تغییر مدل یا Migration، ERD و سند Domain Model را بررسی کنید. پس از تغییر روش نصب، هر دو Runbook Docker و Direct را هماهنگ کنید. هر PDF باید از Markdown مرجع تولید شود؛ PDF منبع اصلی و قابل نگهداری نیست.

## واژه‌نامه کوتاه

| اصطلاح | معنی |
|---|---|
| API | قرارداد ارتباط نرم‌افزارها از طریق درخواست و پاسخ |
| REST | سبک طراحی API بر پایه منابع و HTTP |
| Serializer | تبدیل، اعتبارسنجی و آماده‌سازی داده API در DRF |
| View | نقطه دریافت درخواست HTTP و تولید پاسخ |
| Model | تعریف داده و قواعد ORM در Django |
| Permission | کنترل مجازبودن کاربر برای انجام عملیات |
| OTP | کد یک‌بارمصرف برای تأیید شماره تلفن |
| JWT | توکن امضاشده برای احراز هویت درخواست |
| CSRF | سازوکار کاهش خطر ارسال درخواست ناخواسته از مرورگر |
| Reverse Proxy | واسطی که درخواست را دریافت و به سرویس مقصد هدایت می‌کند |
| Migration | نسخه‌بندی تغییرات ساختار دیتابیس |
| Idempotency | جلوگیری از اثر تکراری یک عملیات در درخواست‌های تکرارشونده |
| Snapshot | تصویر ثابت از کد در یک Commit مشخص |
| Modular Monolith | یک برنامه واحد با ماژول‌های دامنه‌ای تفکیک‌شده |
