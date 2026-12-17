# راهنمای اجرای Demo و آزمون End-to-End MVP

این راهنما برای کد موجود در `main` تهیه شده است. دیگر نیازی به ZIP یا Patch قدیمی `qr-restaurant-mvp-patch` نیست.

## ۱. پیش‌نیاز و Environment

از ریشه مخزن:

```powershell
Copy-Item .env.docker.example .env.docker
```

Secretهای `DJANGO_SECRET_KEY`، `JWT_SIGNING_KEY`، `OTP_DIGEST_SECRET`، `OTP_IDENTIFIER_SECRET` و `DB_PASSWORD` را با مقدارهای تصادفی جایگزین کن. برای Demo محلی `SMS_PROVIDER=console` و `ZARINPAL_SANDBOX=True` را حفظ کن.

## ۲. اجرای Compose و بررسی سلامت

```powershell
docker compose --env-file .env.docker -f infra/docker/compose.yaml config
docker compose --env-file .env.docker -f infra/docker/compose.yaml up -d --build
docker compose --env-file .env.docker -f infra/docker/compose.yaml ps
```

صبر کن `db`، `redis` و `backend` سالم باشند. Backend هنگام Startup، Migration و جمع‌آوری Static را انجام می‌دهد.

## ۳. ایجاد داده و مدیر

```powershell
docker compose --env-file .env.docker -f infra/docker/compose.yaml exec backend python manage.py seed_demo_data
docker compose --env-file .env.docker -f infra/docker/compose.yaml exec backend python manage.py createsuperuser
```

Seed میزهای ۱ تا ۸ و کد دسترسی `123456` را ایجاد می‌کند. در Django Admin یک Category و MenuItem بررسی/ایجاد کن و تصویر غذا را بارگذاری کن. در `Restaurant Settings` مطمئن شو `orders_enabled` روشن است و ساعت محلی داخل بازه مجاز باشد.

## ۴. آماده‌سازی QR میز

۱. وارد `http://localhost:8080/admin/` شو.
۲. بخش Restaurant Tables را باز کن و دقیقاً یک میز را انتخاب کن.
۳. Action با عنوان `Rotate QR token for one selected table` را اجرا کن.
۴. PNG را دانلود و با دستگاه مشتری آزمایش کن.

برای گوشی، قبل از ساخت QR مقدار `FRONTEND_BASE_URL` را روی آدرس LAN قابل دسترسی از گوشی تنظیم کن؛ `localhost` گوشی به کامپیوتر میزبان اشاره نمی‌کند. پس از تغییر Env، Backend را Recreate کن.

## ۵. آزمون OTP و سفارش

در ترمینال جداگانه:

```powershell
docker compose --env-file .env.docker -f infra/docker/compose.yaml logs -f backend
```

در مرورگر منو را باز کن، میز را با QR یا شماره/کد دستی شناسایی کن، یک غذا و افزودنی اختیاری به Cart اضافه کن و Checkout کن. OTP در خروجی Backend چاپ می‌شود؛ آن را در صفحه ورود وارد کن. پس از OTP، نشست مشتری به TableSession متصل می‌شود.

برای آزمون رفع باگ نشست:

- یک سفارش ثبت کن و پرداخت Sandbox را کامل کن.
- سفارش دوم را در همان مرورگر ایجاد کن؛ نباید OTP دوباره درخواست شود.
- صفحه را Reload کن و مسیر سفارش را ادامه بده؛ Refresh Cookie باید نشست مشتری را بازیابی کند، تا وقتی Refresh Token معتبر است.
- بعد از انقضا/ابطال واقعی نشست، ورود مجدد باید لازم باشد.

## ۶. پرداخت Sandbox

در `.env.docker` مقدار `ZARINPAL_SANDBOX=True` و Merchant ID معتبر Sandbox قرار بده. سپس پرداخت را انجام بده. تنها Verify سمت Backend می‌تواند Payment را موفق کند و سفارش را وارد صف آشپزخانه کند. Cancel/Return ناموفق یا نتیجه نامعلوم نباید به‌عنوان پرداخت موفق تلقی شود.

**توجه:** Mock tests آزمون واقعی حساب Sandbox نیستند. پیش از Demo بیرونی، تراکنش موفق و لغوشده را با اعتبارنامه واقعی Sandbox جداگانه بررسی کن.

## ۷. آزمون آشپزخانه

در Django Admin برای حساب کارکنان `is_staff=True` قرار بده. با همان شماره از `/staff/login` و OTP وارد شو. صف در `/staff/orders` هر ۵ ثانیه تازه می‌شود. وضعیت هر آیتم را به ترتیب `IN_PREPARATION` و `READY` تغییر بده. پس از READY شدن تمام آیتم‌ها، عملیات تکمیل Order را انجام بده.

در پیاده‌سازی فعلی `is_staff` مرز دسترسی است؛ نقش مجزای Kitchen Staff و Manager هنوز وجود ندارد.

## ۸. تست‌های خودکار

Full Backend Suite:

```powershell
docker compose --env-file .env.docker -f infra/docker/compose.yaml exec backend python manage.py test
```

Frontend:

```powershell
cd frontend
npm ci
npm run lint
npm run build
```

## ۹. چیزهایی که این Demo پوشش نمی‌دهد

- درخواست و بررسی لغو سفارش و Refund.
- انقضای خودکار Orderهای `PENDING_PAYMENT`.
- Permissionهای تفصیلی کارکنان.
- پنل React مدیریت؛ از Django Admin استفاده می‌شود.
- آزمون واقعی SMS کاوه‌نگار با حساب فعال، مگر آنکه Provider و Template معتبر تنظیم شده باشند.
- Deployment امن Production.
