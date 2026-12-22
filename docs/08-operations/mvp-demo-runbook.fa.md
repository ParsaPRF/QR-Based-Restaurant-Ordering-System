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

۱. وارد `/management/login` شو و با حساب فعال `MANAGER` و OTP وارد شو.
۲. صفحه `/management/tables` را باز کن و میز موردنظر را ایجاد یا انتخاب کن.
۳. QR میز را تولید یا Rotate کن؛ مقدار خام QR فقط هنگام تولید/Rotate در اختیار مدیر قرار می‌گیرد.
۴. PNG را دانلود/چاپ و با دوربین دستگاه مشتری آزمایش کن. Django Admin همچنان برای پشتیبانی فنی و عملیات مورداعتماد در دسترس است.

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

## ۷. ایجاد حساب‌های کارکنان و ورود Manager

مدیر عملیاتی باید از قبل توسط Superuser یا فرایند Provisioning مورداعتماد ایجاد شده باشد، فعال باشد و `staff_role=MANAGER` داشته باشد. تأیید OTP به‌تنهایی نقش Manager ایجاد نمی‌کند.

برای ایجاد کارمند عادی عملیاتی، مدیر از صفحه `/management/staff` استفاده می‌کند. API فقط نقش‌های `KITCHEN` و `SERVICE` را می‌پذیرد و حساب CUSTOMER را به Staff تبدیل نمی‌کند. حساب Staff باید Active باشد. `is_staff` و `is_superuser` فقط مجوزهای Django Admin هستند و برای ورود به صفحات عملیاتی لازم نیستند.

کارمند از `/staff/login` و مدیر از `/management/login` با شماره ثبت‌شده و OTP وارد می‌شود. در Demo با `SMS_PROVIDER=console`، ترمینال Log Backend باید باز بماند تا OTP آزمایشی مشاهده شود:

```powershell
docker compose --env-file .env.docker -f infra/docker/compose.yaml logs -f backend
```

پس از ورود، Frontend نقش را از `GET /api/v1/customer-auth/staff/me/` می‌گیرد و دسترسی را محدود می‌کند؛ Backend نیز Permission را مستقل بررسی می‌کند.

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

موارد زیر مربوط به اجرای هدفمند/گزارش‌شده در زمان تهیه Demo هستند؛ برای Snapshot نهایی به ماتریس `docs/02-requirements/implementation-status.fa.md` مراجعه کنید:

- Backend هدفمند: `python backend/manage.py test apps.orders apps.customer_auth --verbosity 1`؛ ۹۱ تست موفق.
- Frontend: `npm --prefix frontend run lint`؛ موفق.
- Frontend: `npm --prefix frontend run build`؛ موفق. هشدار `INEFFECTIVE_DYNAMIC_IMPORT` گزارش می‌شود، اما Build را متوقف نمی‌کند.
- Docker: Imageهای Backend و Frontend با Compose ساخته و سرویس‌ها اجرا شده‌اند؛ در اجرای بررسی‌شده DB، Redis و Backend وضعیت Healthy داشتند.
- آزمون دستی: ورود نقش‌های Kitchen و Service و گردش سفارش از آماده‌سازی تا تأیید تحویل توسط کاربر آزمایش شده است.

این موارد به معنی اجرای Full Backend Suite یا آزمون واقعی حساب Sandbox زرین‌پال/ارسال SMS با حساب عملیاتی نیستند.

## ۱۰. محدودیت‌های خارج از MVP و پیش از Production

- صفحه مدیریت سفارش‌ها و API جست‌وجوی مدیریتی سفارش‌ها در پنل React هنوز وجود ندارند؛ CRUD کامل مواد اولیه نیز در React ارائه نشده است.
- لغو سفارش، بررسی درخواست لغو و Refund.
- انقضای خودکار سفارش‌های `PENDING_PAYMENT` و سیاست تطبیق نتیجه نامعلوم پرداخت.
- آزمون واقعی ZarinPal Sandbox با Merchant ID معتبر و آزمون ارسال واقعی Kavenegar با API Key و Template معتبر.
- HTTPS، Cookieهای Secure، تنظیمات Production، Backup، مانیتورینگ، سیاست نگهداری داده و Deployment.
- این Docker Compose فقط برای Demo محلی است و نباید مستقیماً روی اینترنت منتشر شود.
