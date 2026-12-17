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

## ۷. ایجاد حساب‌های کارکنان

حساب کارکنان باید پیش از ورود، توسط مدیر در Django Admin ساخته شود. ورود کارکنان از همان OTP استفاده می‌کند؛ ثبت‌نام عمومی کارکنان وجود ندارد.

۱. وارد Django Admin شوید و بخش Users را باز کنید.
۲. کاربر جدید بسازید و `phone_number`، `first_name`، `last_name` و `staff_role` را تعیین کنید.
۳. برای آشپزخانه `KITCHEN`، برای نیروی تحویل `SERVICE` و برای مدیر عملیاتی `MANAGER` را انتخاب کنید.
۴. `is_active` باید روشن باشد. برای دسترسی عملیاتی، روشن‌کردن `is_staff` یا `is_superuser` لازم نیست؛ این دو فیلد فقط مجوزهای Django Admin را کنترل می‌کنند.

نقش‌های عملیاتی در `identity.User.staff_role` نگهداری می‌شوند:

- `CUSTOMER`: حساب عادی مشتری؛ دسترسی به API کارکنان ندارد.
- `KITCHEN`: مشاهده صف آشپزخانه و تغییر وضعیت آیتم‌ها.
- `SERVICE`: مشاهده سفارش‌های آماده و ثبت تحویل.
- `MANAGER`: دسترسی عملیاتی به هر دو گردش آشپزخانه و سرویس؛ پنل مدیریتی React هنوز در محدوده این MVP نیست.

برای Demo محلی با `SMS_PROVIDER=console`، ترمینال لاگ Backend را باز نگه دارید:

```powershell
docker compose --env-file .env.docker -f infra/docker/compose.yaml logs -f backend
```

کارمند از `/staff/login` با شماره ثبت‌شده و OTP وارد می‌شود. Frontend نقش را از `GET /api/v1/customer-auth/staff/me/` دریافت می‌کند و کاربر عادی با پاسخ 403 از پنل کارکنان منع می‌شود.

## ۸. سناریوی End-to-End آشپزخانه و سرویس

۱. با حساب مشتری، میز را با QR یا روش دستی شناسایی کنید.
۲. غذا و افزودنی‌ها را انتخاب کنید، Checkout را انجام دهید و پرداخت را با روش Sandbox تکمیل کنید. فقط پرداختی که Backend آن را Verify کرده باشد وارد صف آشپزخانه می‌شود.
۳. با حساب `KITCHEN` وارد `/staff/orders` شوید. صف فقط سفارش‌های پرداخت‌شده را نشان می‌دهد؛ سفارش‌های فعال و سفارش‌های تحویل‌شده همان روز در فهرست آشپزخانه قابل مشاهده‌اند.
۴. وضعیت هر آیتم را به‌ترتیب `QUEUED → IN_PREPARATION → READY` تغییر دهید. وضعیت کلی سفارش وقتی `READY` می‌شود که همه آیتم‌های آن آماده باشند.
۵. آشپزخانه سفارش را تحویل‌شده یا تکمیل‌شده علامت نمی‌زند. بعد از آماده‌شدن تمام آیتم‌ها، سفارش در صف نیروی سرویس ظاهر می‌شود.
۶. با حساب `SERVICE` وارد `/staff/service` شوید، سفارش آماده را پیدا کنید و پس از تأیید دیالوگ، تحویل به مشتری را ثبت کنید.
۷. Backend سفارش را به `COMPLETED` می‌برد و `ready_at`، `delivered_at` و `delivered_by` را نگه می‌دارد. رویدادهای تغییر وضعیت آیتم، آماده‌شدن سفارش و تحویل در `OrderActivity` ثبت می‌شوند.
۸. سفارش تحویل‌شده از صف فعال سرویس خارج و در تاریخچه همان روز آشپزخانه قابل مشاهده می‌شود.

APIهای عملیاتی کارکنان:

| روش | مسیر | نقش مجاز |
|---|---|---|
| GET | `/api/v1/customer-auth/staff/me/` | کارمند فعال با نقش غیرمشتری |
| GET | `/api/v1/orders/kitchen/` | `KITCHEN`، `MANAGER` |
| PATCH | `/api/v1/orders/kitchen/items/{item_id}/status/` | `KITCHEN`، `MANAGER` |
| GET | `/api/v1/orders/service/ready/` | `SERVICE`، `MANAGER` |
| POST | `/api/v1/orders/service/orders/{order_id}/deliver/` | `SERVICE`، `MANAGER` |

## ۹. اعتبارسنجی انجام‌شده برای این نسخه

موارد زیر روی نسخه فعلی `main` اجرا و بررسی شده‌اند:

- Backend هدفمند: `python backend/manage.py test apps.orders apps.customer_auth --verbosity 1`؛ ۹۱ تست موفق.
- Frontend: `npm --prefix frontend run lint`؛ موفق.
- Frontend: `npm --prefix frontend run build`؛ موفق. هشدار `INEFFECTIVE_DYNAMIC_IMPORT` گزارش می‌شود، اما Build را متوقف نمی‌کند.
- Docker: Imageهای Backend و Frontend با Compose ساخته و سرویس‌ها اجرا شده‌اند؛ در اجرای بررسی‌شده DB، Redis و Backend وضعیت Healthy داشتند.
- آزمون دستی: ورود نقش‌های Kitchen و Service و گردش سفارش از آماده‌سازی تا تأیید تحویل توسط کاربر آزمایش شده است.

این موارد به معنی اجرای Full Backend Suite یا آزمون واقعی حساب Sandbox زرین‌پال/ارسال SMS با حساب عملیاتی نیستند.

## ۱۰. محدودیت‌های خارج از MVP و پیش از Production

- پنل React مدیریت رستوران و مدیریت کارکنان؛ ساخت حساب کارکنان فعلاً از Django Admin انجام می‌شود.
- لغو سفارش، بررسی درخواست لغو و Refund.
- انقضای خودکار سفارش‌های `PENDING_PAYMENT` و سیاست تطبیق نتیجه نامعلوم پرداخت.
- آزمون واقعی ZarinPal Sandbox با Merchant ID معتبر و آزمون ارسال واقعی Kavenegar با API Key و Template معتبر.
- HTTPS، Cookieهای Secure، تنظیمات Production، Backup، مانیتورینگ، سیاست نگهداری داده و Deployment.
- این Docker Compose فقط برای Demo محلی است و نباید مستقیماً روی اینترنت منتشر شود.
