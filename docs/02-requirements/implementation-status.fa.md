# وضعیت پیاده‌سازی — ۲۰ دسامبر ۲۰۲۶

**مبنای منبع:** شاخه `main` در Commit `1cefa35`. ادعاهای قابلیت‌ها با درخت مخزن و کد Runtime همین Commit تطبیق داده شده‌اند. نتایج تست در بخش مرز اعتبارسنجی، شواهد تاریخی و زمان‌دارند؛ این اصلاح مستندات به معنی اجرای دوباره آن مجموعه تست‌ها نیست.

این سند آنچه را که در کد مخزن وجود دارد گزارش می‌کند. وضعیت نیازمندی (`Confirmed` / `Proposed` / `TBD`) تصمیم محصول است؛ وضعیت پیاده‌سازی ارزیابی کد و مسیرهای API است. این دو نباید با هم اشتباه شوند.

## معنی وضعیت اجرایی

- **Implemented:** کد و Endpointهای فعلی از قابلیت پشتیبانی می‌کنند.
- **Partially implemented:** مسیر پایه وجود دارد، اما بخشی از سیاست، رابط کاربری یا عملیات هنوز ناقص است.
- **Not implemented:** در نسخه مبنا مدل/API/جریان اجرایی قابل استفاده پیدا نشد.
- **Pending external verification:** کد وجود دارد، اما آزمون واقعی Provider یا محیط مقصد انجام نشده است.
- **Design only:** در نیازمندی یا مدل‌سازی آمده، ولی قابلیت Runtime فعلی نیست.

## مشتری، Catalog و میز

| قابلیت / شناسه | وضعیت فعلی | شواهد و محدودیت |
|---|---|---|
| منوی عمومی و جزئیات غذا (FR-001 تا FR-004) | پیاده‌سازی شده | `GET /api/v1/catalog/menu/` و `GET /api/v1/catalog/items/{id}/`؛ پاسخ‌ها شامل مواد اولیه فعال هر غذا نیز هستند |
| شناسایی میز با QR یا ورود دستی (FR-001، FR-002، FR-043 تا FR-046) | پیاده‌سازی شده | Resolve QR، بررسی کد دستی، چرخش Token در Admin و تولید PNG |
| نشست میز و اتصال مشتری | پیاده‌سازی شده | `TableSession` و Header با نام `X-Table-Session`؛ نشست مشتری دیگر قابل تصاحب نیست |
| مدیریت منو، دسته و افزودنی (FR-037 تا FR-042) | پیاده‌سازی شده | Django Admin؛ کلید آیکون Category و تصویر `MenuItem.image` |
| مدیریت مواد اولیه و نمایش به مشتری | پیاده‌سازی شده | مدل‌های `Ingredient` و `MenuItemIngredient`؛ مدیریت در Django Admin؛ مواد اولیه فعال در API منو و جزئیات غذا برگردانده می‌شوند؛ `MenuItemDetailsPage` با `IngredientAccordion` نام، مقدار، واحد، توضیح و اختیاری‌بودن ماده را نمایش می‌دهد |
| حساب مشتری و OTP (FR-014 تا FR-017) | پیاده‌سازی شده | Custom User در `identity` و OTP شش‌رقمی، یک‌بارمصرف |
| Rate Limiting OTP | پیاده‌سازی شده | شمارنده Fixed Window در Redis؛ شماره ۵ درخواست در ۱۵ دقیقه، IP برابر ۵۰ درخواست در ۱۵ دقیقه و Cooldown برابر ۶۰ ثانیه |
| بازیابی نشست مشتری | پیاده‌سازی شده | Access JWT ده‌دقیقه‌ای، Refresh Cookie هفت‌روزه HttpOnly با Rotation، CSRF، Token Version و ابطال Access Token |
| API خروج از حساب | پیاده‌سازی شده | خروج از نشست فعلی و همه دستگاه‌ها؛ در UI فعلی کنترل Logout مشتری مشاهده نشد |

## سفارش، پرداخت، آشپزخانه و سرویس

| قابلیت / شناسه | وضعیت فعلی | شواهد و محدودیت |
|---|---|---|
| Cart و تعداد افزودنی (FR-006 تا FR-012) | پیاده‌سازی شده | سبد React؛ پیکربندی متفاوت یک غذا خط جداگانه دارد |
| Checkout و اعتبارسنجی قیمت (FR-020 تا FR-023) | پیاده‌سازی شده | Backend مبلغ را محاسبه می‌کند، Snapshot می‌سازد و مشتری/میز/ساعات را بررسی می‌کند |
| Idempotency در Checkout | پیاده‌سازی شده | Header `Idempotency-Key`، Fingerprint درخواست و Constraint یکتای Customer/Key |
| تاریخچه و جزئیات سفارش (FR-018، FR-019، FR-028) | پیاده‌سازی شده | `GET /orders/` و `GET /orders/{uuid}/` با محدودیت مالکیت؛ Invoice Endpoint مستقل وجود ندارد |
| درخواست پرداخت و Verify زرین‌پال (FR-024 تا FR-027) | در کد پیاده‌سازی شده؛ آزمون خارجی باقی است | آداپتور REST API v4، Callback و Verify سمت سرور؛ آزمون تراکنش واقعی Sandbox با Credential معتبر جداگانه لازم است |
| Retry پرداخت | پیاده‌سازی شده با محدودیت | تلاش‌ها در `PaymentAttempt` ثبت می‌شوند؛ نتیجه UNKNOWN پیش از Retry نیازمند تطبیق است |
| صف و وضعیت آشپزخانه (FR-030 تا FR-035) | پیاده‌سازی شده | فقط سفارش پرداخت‌شده؛ GET صف برای `KITCHEN` و `MANAGER`؛ وضعیت هر آیتم `QUEUED → IN_PREPARATION → READY`؛ Polling پنج‌ثانیه‌ای |
| تحویل سفارش (FR-036) | پیاده‌سازی شده | `SERVICE` و `MANAGER` می‌توانند سفارش READY را تحویل‌شده ثبت کنند؛ Kitchen اجازه تکمیل/تحویل ندارد؛ `delivered_at` و `delivered_by` ذخیره می‌شوند |
| تاریخچه فعالیت سفارش | پیاده‌سازی شده | `OrderActivity` رویدادهای `ITEM_STATUS_CHANGED`، `ORDER_READY` و `ORDER_DELIVERED` را ثبت می‌کند |
| تاریخچه سفارش‌های تحویل‌شده آشپزخانه | پیاده‌سازی شده | صف آشپزخانه سفارش‌های `COMPLETED` تحویل‌شده در روز جاری را نیز برمی‌گرداند |
| انقضای پرداخت معلق (FR-029) | پیاده‌سازی نشده / TBD | مقدار `EXPIRED` در Enum سفارش وجود دارد، اما Workflow خودکار انقضا و پاک‌سازی پیدا نشد |

## مدیریت، لغو و اعلان

| قابلیت / شناسه | وضعیت فعلی | شواهد و محدودیت |
|---|---|---|
| تنظیمات و ساعت کاری مشترک (FR-051 تا FR-054) | پیاده‌سازی شده | Singleton `RestaurantSettings`، منطقه زمانی، `orders_enabled`؛ بازه عبوری از نیمه‌شب رد می‌شود |
| نقش عملیاتی کارکنان | پیاده‌سازی شده | فیلد `identity.User.staff_role` با مقادیر `CUSTOMER`، `KITCHEN`، `SERVICE` و `MANAGER`؛ نقش‌های API با Permissionهای اختصاصی کنترل می‌شوند |
| ورود کارکنان | پیاده‌سازی شده | OTP مشترک؛ `GET /customer-auth/staff/me/` نقش حساب را برمی‌گرداند؛ مشتری عادی پاسخ 403 می‌گیرد |
| مدیریت حساب کارکنان | پیاده‌سازی شده از طریق Django Admin | نام، نام خانوادگی، شماره و نقش در Admin ثبت می‌شوند؛ `is_staff` مجوز جداگانه Django Admin است و برای دسترسی عملیاتی لازم نیست |
| دسترسی عملیاتی Manager | پیاده‌سازی شده | `MANAGER` هر دو گردش Kitchen و Service را می‌بیند؛ پنل مدیریتی اختصاصی React جزو این MVP نیست |
| پنل مدیریت React | پیاده‌سازی نشده | مسیرهای Management فعلاً Placeholder هستند؛ مدیریت از Django Admin انجام می‌شود |
| Django App و APIهای Backend برای Management | پیاده‌سازی نشده | App با نام `management` و Namespace هدف `/api/v1/management/` در طراحی مستند شده‌اند، اما هنوز در Runtime وجود ندارند |
| درخواست/بررسی لغو (FR-048 و FR-049) | پیاده‌سازی نشده | مدل `CancellationRequest` و Route مربوط وجود ندارد |
| چرخه Refund (FR-050) | پیاده‌سازی نشده | مدل `Refund`، آداپتور بازپرداخت و Route مربوط وجود ندارد |
| ارسال OTP با SMS (FR-055) | ناقص / نیازمند آزمون خارجی | کلاینت Kavenegar وجود دارد؛ Docker Demo به‌صورت پیش‌فرض `SMS_PROVIDER=console` است؛ API Key و Template معتبر و تست ارسال واقعی لازم‌اند |
| تاریخچه مستقل تلاش ارسال (FR-057) | به‌عنوان قابلیت دامنه پیاده‌سازی نشده | مدل `Notification`/`NotificationAttempt` و اپ مستقل Notifications وجود ندارد |

## تنظیمات اجرایی مشاهده‌شده

- سرویس‌های Compose: PostgreSQL `17.12-alpine`، Redis `8.6.10-alpine`، Backend جنگو و Frontend با Nginx.
- پورت پیش‌فرض Host: Frontend روی `8080`، PostgreSQL روی `5434`؛ Redis و Backend مستقیماً روی Host منتشر نشده‌اند.
- TTL پیش‌فرض TableSession برابر `14400` ثانیه (۴ ساعت) است.
- OTP: شش رقم، TTL برابر ۱۲۰ ثانیه، Cooldown برابر ۶۰ ثانیه، حداکثر پنج تلاش تأیید.
- JWT: Access برابر ۱۰ دقیقه، Refresh برابر هفت روز، Rotation و Blacklist فعال.
- Demo محلی از HTTP و `DJANGO_DEBUG=True` استفاده می‌کند و Deployment عملیاتی نیست.

## موارد باز

۱. Permissionهای مدیریتی جزئی برای عملیات مستقل و پنل کامل مدیریت React؛ نقش‌های عملیاتی Kitchen/Service پیاده‌سازی شده‌اند.
۲. شرایط واجد شرایط بودن لغو، مرجع تصمیم‌گیر، جریان Refund و Audit History.
۳. سیاست انقضای پرداخت معلق، آزادسازی منابع و تطبیق تراکنش نامعلوم.
۴. پنل مدیریتی React و Permissionهای جزئی‌تر برای مدیریت Catalog، میز و تنظیمات رستوران؛ مدیریت حساب کارکنان فعلاً از Django Admin انجام می‌شود.
۵. آزمون واقعی حساب Sandbox زرین‌پال و حساب/Template کاوه‌نگار.
۶. HTTPS، Cookie امن، Backup، مانیتورینگ، نگهداری داده و Deployment Production.
۷. تنظیم امن تشخیص IP کاربر پشت Reverse Proxy؛ Viewها اکنون از `REMOTE_ADDR` استفاده می‌کنند، درحالی‌که Nginx هدرهای IP را Forward می‌کند.

## مرز اعتبارسنجی

روی نسخه مبنای `main`، دستور هدفمند `python backend/manage.py test apps.orders apps.customer_auth --verbosity 1` اجرا شده و ۹۱ تست موفق گزارش شده است. این نتیجه به معنی اجرای Full Backend Suite یا تست تمام Appها نیست. در شاخه `feature/ingredient-management`، دستور `python manage.py test apps.catalog` از مسیر `backend` اجرا شده و ۲۳ تست Catalog موفق گزارش شده‌اند.

Frontend با `npm --prefix frontend run lint` و `npm --prefix frontend run build` اعتبارسنجی شده است. Docker imageهای Backend و Frontend نیز ساخته شده‌اند و سرویس‌های DB، Redis و Backend در اجرای بررسی‌شده Healthy بوده‌اند. گردش کارکنان از ورود OTP تا آماده‌سازی و تأیید تحویل به‌صورت دستی آزمایش شده است.

تراکنش واقعی ZarinPal Sandbox و ارسال واقعی Kavenegar در این گزارش تأیید نشده‌اند؛ پیش از Demo وابسته به Provider، آن‌ها را با Credential و حساب مقصد معتبر جداگانه بررسی کنید. برای Full Suite از `python backend/manage.py test` استفاده کنید.
