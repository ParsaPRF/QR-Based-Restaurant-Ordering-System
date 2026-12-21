# فهرست URLهای معتبر Backend

**مبنای بررسی:** محتوای فعلی `backend/config/urls.py` و URL configuration برنامه‌ها در شاخه `feature/management-implementation`، در تاریخ ۲۲ دسامبر ۲۰۲۶
**مرجع ثبت مسیرها:** `backend/config/urls.py` و فایل `urls.py` هر Django App
**پیشوند API:** `/api/v1/`

این فهرست فقط مسیرهایی را شامل می‌شود که در URL configuration فعلی Django ثبت شده‌اند. `{id}`، `{user_id}` و `{table_id}` پارامتر مسیر هستند و باید با مقدار واقعی جایگزین شوند.

## پنل و مستندات توسعه

| روش | مسیر | کاربرد | دسترسی / نکته |
|---|---|---|---|
| GET/POST | `/admin/` | پنل Django Admin برای مدیریت کاربران، نقش کارکنان، کاتالوگ، میزها و تنظیمات | ورود با حساب دارای مجوز Django Admin |
| GET | `/api/schema/` | دریافت OpenAPI schema تولیدشده | فقط وقتی `DJANGO_DEBUG=True` |
| GET | `/api/docs/` | رابط تعاملی Swagger UI برای مشاهده و آزمایش API | فقط وقتی `DJANGO_DEBUG=True` |
| GET | `/api/redoc/` | نمایش خوانای مستندات OpenAPI | فقط وقتی `DJANGO_DEBUG=True` |

## احراز هویت مشتری و کارکنان — `customer-auth`

| روش | مسیر کامل | کاربرد | دسترسی / ورودی مهم |
|---|---|---|---|
| GET | `/api/v1/customer-auth/csrf/` | ایجاد/دریافت CSRF token و تنظیم Cookie مربوط | عمومی؛ پیش‌نیاز درخواست‌های POST محافظت‌شده با CSRF |
| POST | `/api/v1/customer-auth/otp/request/` | درخواست کد یک‌بارمصرف برای شماره موبایل | عمومی + CSRF؛ بدنه شامل `phone_number` |
| POST | `/api/v1/customer-auth/otp/verify/` | اعتبارسنجی OTP و صدور Access JWT و Refresh Cookie | عمومی + CSRF؛ بدنه شامل `phone_number` و `otp` |
| POST | `/api/v1/customer-auth/token/refresh/` | تمدید Access JWT و چرخش Refresh Token | Refresh Cookie از نوع HttpOnly + CSRF |
| POST | `/api/v1/customer-auth/logout/` | خروج از نشست فعلی و ابطال Tokenهای همان نشست | Bearer Access Token + CSRF |
| POST | `/api/v1/customer-auth/logout/all/` | خروج از همه نشست‌ها با افزایش `token_version` | Bearer Access Token + CSRF |
| GET | `/api/v1/customer-auth/staff/me/` | دریافت نقش و مشخصات کارمند واردشده | Bearer Access Token؛ حساب `CUSTOMER` پاسخ 403 می‌گیرد |

نقش‌های عملیاتی `KITCHEN`، `SERVICE` و `MANAGER` در `identity.User.staff_role` تعریف شده‌اند. این نقش‌ها مجوزهای عملیاتی‌اند و با `is_staff` که دسترسی به Django Admin را کنترل می‌کند یکی نیستند.

## منو و کاتالوگ عمومی — `catalog`

| روش | مسیر کامل | کاربرد | دسترسی |
|---|---|---|---|
| GET | `/api/v1/catalog/menu/` | دریافت دسته‌های فعال و غذاهای قابل سفارش، همراه AddOnها و مواد اولیه فعال | عمومی |
| GET | `/api/v1/catalog/items/{id}/` | دریافت جزئیات یک غذای قابل نمایش، مواد اولیه فعال و افزودنی‌های مجاز آن | عمومی |

API عمومی کاتالوگ فقط خواندنی است. عملیات مدیریتی کاتالوگ از مسیرهای Management API در بخش بعد انجام می‌شود.

## مدیریت — `management`

تمام مسیرهای این بخش به Bearer Access JWT و نقش عملیاتی `MANAGER` نیاز دارند. APIهای مدیریت زیر پیشوند یکپارچه `/api/v1/management/` قرار دارند.

### داشبورد

| روش | مسیر کامل | کاربرد | دسترسی |
|---|---|---|---|
| GET | `/api/v1/management/dashboard/` | دریافت خلاصه شاخص‌های عملیاتی داشبورد مدیریت | مدیر (`MANAGER`) |

### مدیریت کاتالوگ

| روش | مسیر کامل | کاربرد | دسترسی |
|---|---|---|---|
| GET, POST | `/api/v1/management/catalog/categories/` | فهرست دسته‌بندی‌ها یا ایجاد دسته‌بندی | مدیر (`MANAGER`) |
| GET, PUT, PATCH | `/api/v1/management/catalog/categories/{id}/` | دریافت یا ویرایش دسته‌بندی | مدیر (`MANAGER`) |
| GET, POST | `/api/v1/management/catalog/items/` | فهرست اقلام منو یا ایجاد قلم منو | مدیر (`MANAGER`) |
| GET, PUT, PATCH | `/api/v1/management/catalog/items/{id}/` | دریافت یا ویرایش قلم منو | مدیر (`MANAGER`) |

### مدیریت کارکنان

| روش | مسیر کامل | کاربرد | دسترسی |
|---|---|---|---|
| GET, POST | `/api/v1/management/staff/` | فهرست کارکنان عملیاتی یا ایجاد حساب کارمند | مدیر (`MANAGER`)؛ نقش‌های قابل مدیریت `KITCHEN` و `SERVICE` |
| GET, PATCH | `/api/v1/management/staff/{user_id}/` | دریافت یا ویرایش مشخصات، نقش عملیاتی و وضعیت فعال‌بودن کارمند | مدیر (`MANAGER`)؛ حذف حساب در این قرارداد وجود ندارد |

### تنظیمات رستوران

| روش | مسیر کامل | کاربرد | دسترسی / نکته |
|---|---|---|---|
| GET, PATCH | `/api/v1/management/settings/` | دریافت و ویرایش پروفایل برند، تصاویر، اطلاعات تماس، ساعات کاری، منطقه زمانی و وضعیت پذیرش سفارش | مدیر (`MANAGER`)؛ ویرایش تصویر با `multipart/form-data`، حذف تصویر با `clear_logo`، `clear_hero_image` یا `clear_about_image` |

این API رکورد Singleton تنظیمات رستوران را ویرایش می‌کند و Migration جدیدی لازم ندارد. اعتبار منطقه زمانی IANA و ترتیب ساعت شروع/پایان در Backend بررسی می‌شود. بازه کاری عبوری از نیمه‌شب در نسخه فعلی پشتیبانی نمی‌شود. `currently_accepting_orders` فقط‌خواندنی است و نشان می‌دهد در لحظه پاسخ، هم کلید پذیرش روشن است و هم زمان محلی داخل بازه کاری قرار دارد.

### مدیریت میزها و QR

| روش | مسیر کامل | کاربرد | دسترسی / نکته |
|---|---|---|---|
| GET, POST | `/api/v1/management/tables/` | فهرست میزها یا ایجاد میز؛ پاسخ ایجاد می‌تواند اطلاعات یک‌باره کد دسترسی و QR را برگرداند | مدیر (`MANAGER`) |
| GET, PATCH | `/api/v1/management/tables/{table_id}/` | دریافت اطلاعات میز یا ویرایش شماره میز | مدیر (`MANAGER`)؛ `table_id` از نوع UUID |
| POST | `/api/v1/management/tables/{table_id}/access-code/` | تنظیم مجدد کد دسترسی شش‌رقمی | مدیر (`MANAGER`)؛ کد جدید فقط در پاسخ عملیات برگردانده می‌شود |
| POST | `/api/v1/management/tables/{table_id}/activate/` | فعال‌سازی میز | مدیر (`MANAGER`) |
| POST | `/api/v1/management/tables/{table_id}/deactivate/` | غیرفعال‌سازی میز و لغو نشست‌های فعال آن | مدیر (`MANAGER`) |
| POST | `/api/v1/management/tables/{table_id}/qr/rotate/` | صدور QR جدید و بی‌اعتبارکردن توکن قبلی همان میز | مدیر (`MANAGER`)؛ توکن خام فقط در پاسخ تولید برگردانده می‌شود |
| POST | `/api/v1/management/tables/{table_id}/qr/revoke/` | ابطال QR یک میز بدون لغو نشست‌های فعال آن | مدیر (`MANAGER`) |
| POST | `/api/v1/management/tables/qr/revoke-all/` | ابطال همه QRهای صادرشده میزها بدون لغو نشست‌های فعال | مدیر (`MANAGER`)؛ عملیات سراسری و نیازمند تأیید در UI |

پاسخ فهرست میزها وضعیت QR را با `qr_status` و زمان انقضا را با `qr_token_expires_at` گزارش می‌کند. وضعیت QR می‌تواند `active`، `expired` یا `inactive` باشد. مقدار `has_qr_code` به‌تنهایی جایگزین بررسی وضعیت و انقضا نیست.

## شناسایی میز و نشست — `tables`

| روش | مسیر کامل | کاربرد | دسترسی / ورودی مهم |
|---|---|---|---|
| POST | `/api/v1/tables/qr/resolve/` | اعتبارسنجی توکن QR و ایجاد `TableSession` | عمومی؛ بدنه شامل `token`؛ QR باید صادرشده، منقضی‌نشده و متعلق به میز فعال باشد |
| POST | `/api/v1/tables/manual/verify/` | اعتبارسنجی شماره میز و کد دسترسی و ایجاد نشست | عمومی؛ بدنه شامل `table_number` و `access_code`؛ دارای Rate Limit |
| GET | `/api/v1/tables/sessions/current/` | دریافت خلاصه نشست میز فعلی | هدر `X-Table-Session` |
| DELETE | `/api/v1/tables/sessions/current/` | ابطال نشست میز فعلی | هدر `X-Table-Session` |
| POST | `/api/v1/tables/sessions/current/attach-customer/` | اتصال مشتری احراز‌شده به نشست میز | Bearer Access Token + `X-Table-Session` |

توکن نشست میز با Header به نام `X-Table-Session` ارسال می‌شود. این توکن جایگزین احراز هویت مشتری نیست.

توکن QR با `secrets.token_urlsafe(32)` تولید می‌شود. فقط SHA-256 digest و زمان انقضا در دیتابیس نگهداری می‌شوند. مدت اعتبار پیش‌فرض QR برابر ۳۰ روز (`TABLE_QR_TOKEN_TTL_SECONDS=2592000`) و مستقل از مدت نشست میز (`TABLE_SESSION_TTL_SECONDS`، پیش‌فرض چهار ساعت) است. انقضای QR هنگام Resolve در Backend بررسی می‌شود و به Job زمان‌بندی‌شده نیاز ندارد. تغییر TTL محیطی بر QRهای صادرشده قبلی اثر بازنگرانه ندارد؛ برای تمدید QR قبلی باید آن را Rotate کرد.

ابطال QR به‌تنهایی نشست‌های فعال را لغو نمی‌کند. غیرفعال‌سازی میز، مطابق رفتار مستقل میز، نشست‌های فعال آن میز را لغو می‌کند.

## سفارش‌ها — `orders`

| روش | مسیر کامل | کاربرد | دسترسی / ورودی مهم |
|---|---|---|---|
| POST | `/api/v1/orders/checkout/` | اعتبارسنجی سبد و ساخت Order و Payment مستقل | Bearer Access Token، `X-Table-Session` و `Idempotency-Key`؛ بدنه شامل `items` و در صورت نیاز `customer_note` |
| GET | `/api/v1/orders/` | فهرست سفارش‌های مشتری واردشده | Bearer Access Token؛ فقط سفارش‌های همان مشتری |
| GET | `/api/v1/orders/{order_id}/` | جزئیات یک سفارش متعلق به مشتری واردشده | Bearer Access Token؛ `order_id` از نوع UUID |
| GET | `/api/v1/orders/kitchen/` | صف سفارش‌های پرداخت‌شده و تاریخچه تحویل همان روز | نقش `KITCHEN` یا `MANAGER` |
| PATCH | `/api/v1/orders/kitchen/items/{item_id}/status/` | تغییر وضعیت آماده‌سازی یک OrderItem | نقش `KITCHEN` یا `MANAGER`؛ بدنه شامل `status` |
| GET | `/api/v1/orders/service/ready/` | دریافت سفارش‌های آماده تحویل | نقش `SERVICE` یا `MANAGER` |
| POST | `/api/v1/orders/service/orders/{order_id}/deliver/` | ثبت تحویل سفارش READY و تغییر وضعیت Order به `COMPLETED` | نقش `SERVICE` یا `MANAGER`؛ `order_id` از نوع UUID |

در Checkout، Backend قیمت نهایی را خودش محاسبه می‌کند. ارسال مبلغ از Frontend مرجع محاسبه نیست. برای جلوگیری از ساخت سفارش تکراری، `Idempotency-Key` الزامی است.

## پرداخت — `payments`

| روش | مسیر کامل | کاربرد | دسترسی / ورودی مهم |
|---|---|---|---|
| POST | `/api/v1/payments/{payment_id}/request/` | ایجاد یا ادامه PaymentAttempt و دریافت URL پرداخت زرین‌پال | مشتری احراز‌شده و مالک Payment؛ `payment_id` از نوع UUID |
| GET | `/api/v1/payments/zarinpal/callback/` | دریافت بازگشت مرورگر از زرین‌پال، Verify سمت سرور و انتقال به صفحه نتیجه Frontend | Callback عمومی؛ پارامترهای Query شامل `Authority` و `Status` |

Callback فعلی مسیر بازگشت GET زرین‌پال است؛ مسیر عمومی Webhook یا API جداگانه Refund در پروژه ثبت نشده است. Redirect مرورگر به‌تنهایی اثبات پرداخت موفق نیست.

## اطلاعات عمومی رستوران — `restaurant`

| روش | مسیر کامل | کاربرد | دسترسی |
|---|---|---|---|
| GET | `/api/v1/restaurant/public-info/` | دریافت اطلاعات عمومی برند/رستوران برای صفحات Frontend مانند About | عمومی |

## مسیرهایی که در Backend ثبت نشده‌اند

موارد زیر را نباید به‌عنوان API موجود استفاده کرد، مگر اینکه بعداً در `urls.py` ثبت و تست شوند:

- `/api/v1/customers/me/`
- `/api/v1/orders/{order_id}/invoice/`
- `/api/v1/orders/{order_id}/cancellation-requests/`
- `/api/v1/payments/webhooks/{provider}/`
- `/api/v1/payments/{payment_id}/status/`
- هر مسیر API مربوط به Refund یا CRUD مستقل Ingredient
