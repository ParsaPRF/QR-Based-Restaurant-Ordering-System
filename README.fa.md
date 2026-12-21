# سامانه سفارش‌گیری رستوران مبتنی بر QR

سامانه وب سفارش‌گیری رستوران با منوی عمومی، نمایش مواد اولیه غذا، شناسایی میز از طریق QR یا ورود دستی، احراز OTP مشتری، سبد خرید، پرداخت آنلاین، صف آشپزخانه و گردش تحویل Service.

> **وضعیت پروژه در ۲۱ دسامبر ۲۰۲۶:** جریان اصلی MVP و بخشی از پنل مدیر روی شاخه `feature/management-implementation` پیاده‌سازی شده‌اند: ورود مدیر، Dashboard، مدیریت دسته/غذا، کارکنان و میزها. QR به‌صورت پیش‌فرض ۳۰ روز اعتبار دارد و امکان Rotate و ابطال تکی/سراسری آن وجود دارد. صفحه‌های Orders و Settings پنل مدیریت هنوز Placeholder هستند. Full Backend Suite با ۲۴۶ تست موفق، Frontend Lint/Build و Build/اجرای Docker بررسی شده‌اند؛ اسکن دوربین گوشی و چاپ فیزیکی QR همچنان به آزمون دستگاه واقعی نیاز دارند. لغو/Refund و انقضای خودکار سفارش پرداخت‌نشده پیاده‌سازی نشده‌اند. این نسخه برای توسعه و Demo محلی مناسب است، اما Production-ready نیست.

[English README](README.md)

## قابلیت‌های پیاده‌سازی‌شده

### مشتری
- مشاهده عمومی منو و جزئیات غذا بدون ورود.
- مشاهده مواد اولیه فعال، مقدار، واحد و توضیحات آن‌ها در صفحه جزئیات غذا.
- شناسایی میز با QR یا شماره میز و کد دسترسی.
- احراز شماره موبایل با OTP و ایجاد/بازیابی حساب دائمی مشتری.
- نگهداری Access Token در حافظه Frontend و Refresh Token در HttpOnly Cookie.
- تمدید خودکار Access Token از طریق Refresh Cookie و محافظت CSRF.
- نگهداری نشست میز در `sessionStorage`.
- سبد خرید با افزودنی اختیاری و تعداد مستقل برای هر افزودنی.
- اعتبارسنجی قیمت و موجودی در Backend هنگام Checkout.
- ثبت سفارش مستقل، ایجاد Payment و شروع پرداخت زرین‌پال.
- تاریخچه سفارش و مشاهده جزئیات سفارش.

### عملیات رستوران
- مدیریت Category، MenuItem، Addon و قیمت رابطه MenuItemAddon در Django Admin.
- بارگذاری تصویر غذا از طریق پنل مدیریت.
- مدیریت میز از پنل React، کد دسترسی، QR قابل دانلود/چاپ، انقضای پیش‌فرض ۳۰روزه، Rotate و ابطال QR تکی/سراسری؛ ابطال QR نشست فعال را لغو نمی‌کند.
- تنظیم یک بازه ساعت کاری مشترک، منطقه زمانی و فعال/غیرفعال‌کردن پذیرش سفارش.
- مشاهده سفارش‌های پرداخت‌شده در صف آشپزخانه.
- تغییر وضعیت هر OrderItem از `QUEUED` به `IN_PREPARATION` و سپس `READY` توسط Kitchen/Manager.
- نمایش سفارش‌های READY در صف Service.
- ثبت تحویل واقعی و تغییر Order به `COMPLETED` فقط توسط `SERVICE` یا `MANAGER` پس از آماده‌شدن همه آیتم‌ها؛ زمان، کاربر و رویداد تحویل ذخیره می‌شوند.

### پنل مدیریت
- ورود مدیر با OTP و کنترل نقش `MANAGER` در Frontend و Backend.
- Dashboard عملیاتی بدون نمایش درآمد.
- مدیریت دسته‌بندی و غذاهای منو؛ مدیریت پیشرفته مواد اولیه و افزودنی‌ها همچنان در Django Admin انجام می‌شود.
- مدیریت کارکنان فقط برای نقش‌های `KITCHEN` و `SERVICE`.
- مدیریت میز، فعال/غیرفعال‌سازی، بازنشانی کد دسترسی، ساخت/Rotate/ابطال QR و ابطال سراسری.
- صفحه‌های `/management/orders` و `/management/settings` هنوز Placeholder هستند.

### پرداخت و امنیت
- آداپتور زرین‌پال با پشتیبانی تنظیمات Sandbox و Production.
- Verify سمت Backend؛ Redirect مرورگر به‌تنهایی موفقیت پرداخت محسوب نمی‌شود.
- مبلغ داخلی بر حسب تومان و محاسبات مالی با Decimal.
- OTP، محدودیت نرخ و وضعیت موقت در Redis.
- Refresh Token چرخشی، Blacklist، ابطال Access Token و `token_version`.
- Idempotency در Checkout با `Idempotency-Key`.

## فناوری‌ها

| بخش | فناوری |
|---|---|
| Frontend | React 19، React Router، Vite 8 |
| Backend | Python 3.13، Django 5.2، Django REST Framework |
| Database | PostgreSQL 17 |
| Temporary State | Redis 8 |
| Web Server | Nginx |
| Payment | ZarinPal REST API v4 |
| SMS | Kavenegar adapter؛ در Demo محلی از Console provider استفاده می‌شود |
| Container | Docker و Docker Compose v2 |

## اجرای Demo با Docker Compose

فرمان‌ها را از ریشه Repository اجرا کن.

### ۱. پیش‌نیازها

- Git
- Docker Desktop یا Docker Engine همراه Docker Compose v2

### ۲. ساخت Environment

```powershell
Copy-Item .env.docker.example .env.docker
```

فایل `.env.docker` را باز کن و مقادیر تصادفی و منحصربه‌فرد برای این Secretها قرار بده:

- `DJANGO_SECRET_KEY`
- `JWT_SIGNING_KEY`
- `OTP_DIGEST_SECRET`
- `OTP_IDENTIFIER_SECRET`
- `DB_PASSWORD`

برای تولید پنج Secret تصادفی:

```powershell
python -c "import secrets; [print(secrets.token_urlsafe(48)) for _ in range(5)]"
```

برای Demo محلی این تنظیمات را حفظ کن:

```dotenv
SMS_PROVIDER=console
ZARINPAL_SANDBOX=True
```

در حالت `console` پیامک واقعی ارسال نمی‌شود و OTP در لاگ Backend دیده می‌شود. برای آغاز پرداخت Sandbox باید `ZARINPAL_MERCHANT_ID` معتبر داشته باشی؛ مقدار خالی اجازه شروع پرداخت نمی‌دهد.

### ۳. اعتبارسنجی و اجرای سرویس‌ها

```powershell
docker compose --env-file .env.docker -f infra/docker/compose.yaml config
docker compose --env-file .env.docker -f infra/docker/compose.yaml up -d --build
docker compose --env-file .env.docker -f infra/docker/compose.yaml ps
```

Backend پیش از اجرای Gunicorn، Migrationها و `collectstatic` را اجرا می‌کند. صبر کن سرویس‌های `db`، `redis` و `backend` سالم شوند.

### ۴. داده Demo و حساب مدیریت

```powershell
docker compose --env-file .env.docker -f infra/docker/compose.yaml exec backend python manage.py seed_demo_data
docker compose --env-file .env.docker -f infra/docker/compose.yaml exec backend python manage.py createsuperuser
```

داده Seed شامل میزهای ۱ تا ۸، کد دسترسی آزمایشی `123456`، پذیرش سفارش فعال و تنظیمات ساعت کاری Demo در منطقه `Asia/Tehran` است. مشتری، سفارش و پرداخت ساختگی ساخته نمی‌شود. تصویر غذا را از Admin بارگذاری کن.

### ۵. آدرس‌ها

| سرویس | آدرس پیش‌فرض |
|---|---|
| منوی مشتری | `http://localhost:8080` |
| Django Admin | `http://localhost:8080/admin/` |
| API | `http://localhost:8080/api/v1/` |
| صف آشپزخانه | `http://localhost:8080/staff/orders` |
| ورود کارکنان | `http://localhost:8080/staff/login` |
| ورود مدیر | `http://localhost:8080/management/login` |
| Dashboard مدیر | `http://localhost:8080/management` |
| مدیریت Catalog | `http://localhost:8080/management/catalog` |
| مدیریت میزها | `http://localhost:8080/management/tables` |
| مدیریت کارکنان | `http://localhost:8080/management/staff` |
| PostgreSQL از Host | `127.0.0.1:5434` |

در محیط فعلی این شاخه پورت Frontend برابر `8082` بود؛ در آدرس‌های بالا پورت واقعی `APP_PORT` را قرار بده. برای اسکن QR با گوشی، `FRONTEND_BASE_URL` باید یک آدرس LAN یا عمومی قابل دسترسی از گوشی باشد؛ `localhost` گوشی به کامپیوتر رستوران اشاره نمی‌کند. TTL پیش‌فرض QR برابر ۳۰ روز است و با `TABLE_QR_TOKEN_TTL_SECONDS` تنظیم می‌شود.

### ۶. مشاهده OTP در Demo

```powershell
docker compose --env-file .env.docker -f infra/docker/compose.yaml logs -f backend
```

درخواست OTP را از Frontend بفرست و کد را در خروجی Backend پیدا کن. کد ورود میز (`123456`) با OTP مشتری متفاوت است.

### ۷. پرداخت Sandbox

`ZARINPAL_SANDBOX=True` را نگه دار و Merchant ID معتبر Sandbox را در `.env.docker` قرار بده. جریان پرداخت در کد پیاده‌سازی شده، اما تست واقعی با حساب و اعتبارنامه مقصد باید جداگانه انجام شود؛ تست‌های Mock جای آن را نمی‌گیرند.

## اجرای تست‌ها

Backend:

```powershell
docker compose --env-file .env.docker -f infra/docker/compose.yaml exec backend python manage.py test
```

Frontend (Node.js 22):

```powershell
cd frontend
npm ci
npm run lint
npm run build
```

## ساختار مخزن

```text
backend/       Django apps, API, services, migrations
frontend/      React feature-based application
infra/docker/  Docker Compose
 docs/         Requirements, architecture, modeling, ADRs, runbooks
```

## محدودیت‌های شناخته‌شده MVP

- جریان درخواست لغو، بررسی لغو و Refund هنوز پیاده‌سازی نشده است.
- دسترسی عملیاتی کارکنان بر اساس `staff_role` و Permissionهای سمت سرور کنترل می‌شود؛ `is_staff` فقط دسترسی به Django Admin را کنترل می‌کند.
- انقضای خودکار و پاک‌سازی Orderهای `PENDING_PAYMENT` پیاده‌سازی نشده است.
- ساعات کاری عبوری از نیمه‌شب پشتیبانی نمی‌شود.
- پنل React مدیریت برای Dashboard، Catalog، Tables و Staff پیاده‌سازی شده است؛ صفحه‌های Orders و Settings هنوز Placeholder هستند. مدیریت پیشرفته مواد اولیه و افزودنی‌ها در Django Admin باقی مانده است.
- ارسال OTP واقعی به Kavenegar به Credential و Template معتبر و آزمون محیط مقصد نیاز دارد؛ Demo پیش‌فرض Console است.
- HTTPS، Cookie امن، مانیتورینگ، Backup/Restore، سیاست نگهداری داده و Deployment Production هنوز نیازمند طراحی و آزمون مستقل‌اند.

## مستندات

- [فهرست مستندات](docs/README.fa.md)
- [وضعیت پیاده‌سازی قابلیت‌ها](docs/02-requirements/implementation-status.fa.md)
- [راهنمای Demo با Docker](docs/08-operations/docker-demo-runbook.fa.md)
- [راهنمای مدیریت میز و QR](docs/08-operations/table-qr-admin-runbook.fa.md)
- [راهنمای Git](docs/08-operations/git-workflow.fa.md)
- [طرح API و مرجع OpenAPI](docs/06-system-design/api-outline.fa.md)
- [طراحی پنل مدیریت](docs/06-system-design/management-panel-design.fa.md)
- [طراحی کلاس‌های مدیریت](docs/05-modeling/management-class-design.fa.md)
- [ADR-0009: مرز پنل مدیریت و Backend](docs/07-decisions/0009-management-interface-and-backend-boundaries.fa.md)

### مستندات تعاملی API (فقط محیط توسعه)

در Backend و زمانی که `DJANGO_DEBUG=True` باشد، Schema و رابط‌های تعاملی API در این مسیرها در دسترس‌اند:

- Schema از نوع OpenAPI: `/api/schema/`
- رابط Swagger UI: `/api/docs/`
- رابط ReDoc: `/api/redoc/`

در Docker Demo با پورت پیش‌فرض، نشانی Swagger برابر `http://localhost:8080/api/docs/` و نشانی ReDoc برابر `http://localhost:8080/api/redoc/` است. اگر `APP_PORT` را تغییر داده‌ای، همان پورت را در نشانی جایگزین کن. این Routeها فقط در حالت Debug ثبت می‌شوند و با `DJANGO_DEBUG=False` در دسترس نیستند.

---

این پروژه برای Demo و توسعه محلی است. `DJANGO_DEBUG=True` و HTTP را مستقیماً در اینترنت منتشر نکن.
