# فهرست URLهای معتبر Backend

**نسخه مرجع:** شاخه `main`، Commit `5876477`، تاریخ ۲۲ دسامبر ۲۰۲۶
**منبع ثبت مسیرها:** `backend/config/urls.py` و فایل‌های `urls.py` هر App
**پیشوند API:** `/api/v1/`

این فهرست فقط مسیرهایی را معرفی می‌کند که در URL configuration همین Snapshot ثبت شده‌اند. پارامترهایی مانند `{id}`، `{user_id}`، `{table_id}` و `{order_id}` باید با مقدار واقعی جایگزین شوند. این سند قرارداد کامل تمام فیلدهای Serializer نیست؛ برای جزئیات دقیق ورودی و خروجی از Swagger/OpenAPI و Serializer مربوط استفاده کنید.

## مبنای آدرس‌دهی

| روش اجرا | Base URL نمونه | توضیح |
|---|---|---|
| Docker Compose، نمونه پیش‌فرض | `http://localhost:8080` | مقدار `APP_PORT` در `.env.docker.example` برابر `8080` است. |
| Docker Compose، محیط محلی این پروژه | `http://localhost:8082` | در فایل `.env.docker` محلی می‌توان `APP_PORT=8082` گذاشت. |
| اجرای مستقیم Django | `http://127.0.0.1:8000` | Backend با `runserver` اجرا می‌شود. |

در تمام جدول‌ها مسیرها نسبت به Base URL نوشته شده‌اند. به‌جز مسیرهای دارای پیشوند `/api/v1/`، نشانی‌های `/admin/` و `/api/schema/` مسیرهای سطح ریشه‌اند.

## پنل Django و مستندات API

| روش | مسیر | کاربرد | دسترسی / نکته |
|---|---|---|---|
| GET/POST | `/admin/` | رابط Django Admin برای کاربران، مجوزهای Django و داده‌های دامنه‌ای که در Admin ثبت شده‌اند | ورود با حساب دارای مجوز Django Admin؛ نقش عملیاتی `MANAGER` به‌تنهایی معادل `is_staff` نیست. |
| GET | `/api/schema/` | دریافت OpenAPI Schema | فقط وقتی `DJANGO_DEBUG=True` |
| GET | `/api/docs/` | رابط Swagger UI برای مشاهده و آزمایش API | فقط وقتی `DJANGO_DEBUG=True` |
| GET | `/api/redoc/` | رابط ReDoc برای مطالعه Schema | فقط وقتی `DJANGO_DEBUG=True` |

## احراز هویت مشتری و کارکنان — `customer-auth`

| روش | مسیر کامل | کاربرد | دسترسی / ورودی مهم |
|---|---|---|---|
| GET | `/api/v1/customer-auth/csrf/` | دریافت CSRF Token و تنظیم Cookie مربوط | عمومی؛ پیش‌نیاز درخواست‌های POST محافظت‌شده با CSRF |
| POST | `/api/v1/customer-auth/otp/request/` | درخواست کد یک‌بارمصرف | عمومی + CSRF؛ JSON شامل `phone_number` |
| POST | `/api/v1/customer-auth/otp/verify/` | اعتبارسنجی OTP و صدور Access JWT و Refresh Cookie | عمومی + CSRF؛ JSON شامل `phone_number` و `otp` شش‌رقمی |
| POST | `/api/v1/customer-auth/token/refresh/` | تمدید Access Token و چرخش Refresh Token | Refresh Cookie با نام `refresh_token` از نوع HttpOnly + CSRF |
| POST | `/api/v1/customer-auth/logout/` | ابطال نشست فعلی و حذف Refresh Cookie مرورگر | Bearer Access Token + CSRF |
| POST | `/api/v1/customer-auth/logout/all/` | خروج از همه نشست‌ها با افزایش `token_version` | Bearer Access Token + CSRF |
| GET | `/api/v1/customer-auth/staff/me/` | دریافت نقش و نام حساب کارکنان یا مدیر | Bearer Access Token؛ حساب `CUSTOMER` پاسخ 403 می‌گیرد |

نقش‌های عملیاتی در `identity.User.staff_role` تعریف شده‌اند: `CUSTOMER`، `KITCHEN`، `SERVICE` و `MANAGER`. این نقش‌ها مجوزهای داخل محصول‌اند و با `is_staff` و `is_superuser` جنگو یکی نیستند.

## منو و کاتالوگ عمومی — `catalog`

| روش | مسیر کامل | کاربرد | دسترسی |
|---|---|---|---|
| GET | `/api/v1/catalog/menu/` | دریافت دسته‌بندی‌های فعال، غذاهای قابل سفارش، افزودنی‌های مجاز و مواد اولیه فعال | عمومی |
| GET | `/api/v1/catalog/items/{id}/` | دریافت جزئیات یک غذای قابل نمایش، مواد اولیه فعال و افزودنی‌های مجاز آن | عمومی |

API عمومی کاتالوگ فقط خواندنی است. قیمت و وضعیت دسترسی افزودنی در رابطه `MenuItemAddon` تعریف می‌شود؛ بنابراین یک AddOn می‌تواند برای غذاهای مختلف قیمت متفاوت داشته باشد.

## مدیریت — `management`

تمام Endpointهای زیر به Access JWT معتبر و نقش عملیاتی فعال `MANAGER` نیاز دارند. مجوز سمت سرور با `IsManager` اعمال می‌شود. گارد React جایگزین کنترل دسترسی Backend نیست.

### داشبورد

| روش | مسیر کامل | کاربرد |
|---|---|---|
| GET | `/api/v1/management/dashboard/` | دریافت خلاصه شاخص‌های عملیاتی و وضعیت ساعت کاری؛ داشبورد درآمدمحور نیست. |

### دسته‌بندی‌ها

| روش | مسیر کامل | کاربرد |
|---|---|---|
| GET, POST | `/api/v1/management/catalog/categories/` | فهرست یا ایجاد دسته‌بندی؛ فیلتر `search` پشتیبانی می‌شود. |
| GET, PUT, PATCH | `/api/v1/management/catalog/categories/{id}/` | دریافت یا ویرایش دسته‌بندی |

### غذاهای منو

| روش | مسیر کامل | کاربرد / فیلتر |
|---|---|---|
| GET, POST | `/api/v1/management/catalog/items/` | فهرست یا ایجاد غذا؛ فیلترهای `search`، `category_id` و `is_available` |
| GET, PUT, PATCH | `/api/v1/management/catalog/items/{id}/` | دریافت یا ویرایش غذا؛ دریافت تصویر و فایل با `multipart/form-data` نیز پشتیبانی می‌شود. |

در ایجاد/ویرایش غذا، فیلد نوشتنی `addon_links` برای تنظیم ارتباط افزودنی با همان غذا استفاده می‌شود. هر سطر شامل `addon_id`، `price` و در صورت نیاز `is_available` و `sort_order` است. قیمت به رابطه غذا-افزودنی تعلق دارد، نه به رکورد عمومی AddOn.

### افزودنی‌ها

| روش | مسیر کامل | کاربرد / فیلتر |
|---|---|---|
| GET, POST | `/api/v1/management/catalog/addons/` | فهرست یا ایجاد افزودنی؛ فیلترهای `search` و `is_active` |
| GET, PATCH | `/api/v1/management/catalog/addons/{id}/` | دریافت یا ویرایش نام، توضیح و وضعیت فعال‌بودن افزودنی |

غیرفعال‌کردن AddOn باعث حذف تاریخچه سفارش‌های قبلی نمی‌شود. قیمت هر افزودنی برای هر غذا در `MenuItemAddon.price` نگهداری می‌شود.

### کارکنان

| روش | مسیر کامل | کاربرد / فیلتر |
|---|---|---|
| GET, POST | `/api/v1/management/staff/` | فهرست یا ایجاد حساب کارکنان؛ فقط نقش‌های `KITCHEN` و `SERVICE` قابل ایجادند. فیلترهای `search`، `staff_role`، `is_active` و Pagination با `page` و `page_size` وجود دارند. |
| GET, PATCH | `/api/v1/management/staff/{user_id}/` | دریافت یا ویرایش نام، نام خانوادگی، نقش عملیاتی و وضعیت فعال‌بودن کارمند؛ حذف حساب در قرارداد وجود ندارد. |

حساب `MANAGER` از این API ایجاد نمی‌شود و باید از مسیر قابل اعتماد Provision شود. تبدیل حساب `CUSTOMER` به Staff در این API مجاز نیست. تغییر نقش یا فعال‌بودن، نشست‌های قبلی حساب را با سازوکار Token Version بی‌اعتبار می‌کند.

### تنظیمات رستوران

| روش | مسیر کامل | کاربرد / نکته |
|---|---|---|
| GET, PATCH | `/api/v1/management/settings/` | دریافت و ویرایش پروفایل برند، تصاویر، اطلاعات تماس، ساعات کاری، منطقه زمانی و کلید پذیرش سفارش؛ تصویر با `multipart/form-data` قابل ارسال است. |

برای حذف تصویر از فیلدهای `clear_logo`، `clear_hero_image` یا `clear_about_image` استفاده می‌شود. `currently_accepting_orders` مقدار محاسبه‌شده و فقط‌خواندنی است. تنظیمات در Singleton مدل `RestaurantSettings` ذخیره می‌شوند.

### میزها و QR

| روش | مسیر کامل | کاربرد / نکته |
|---|---|---|
| GET, POST | `/api/v1/management/tables/` | فهرست یا ایجاد میز؛ فهرست از `search`، `is_active` و Pagination پشتیبانی می‌کند. پاسخ ایجاد می‌تواند کد دسترسی و QR یک‌باره را برگرداند. |
| GET, PATCH | `/api/v1/management/tables/{table_id}/` | دریافت اطلاعات میز یا ویرایش شماره میز؛ شناسه از نوع UUID است. |
| POST | `/api/v1/management/tables/{table_id}/access-code/` | تنظیم مجدد کد دسترسی شش‌رقمی |
| POST | `/api/v1/management/tables/{table_id}/activate/` | فعال‌سازی میز |
| POST | `/api/v1/management/tables/{table_id}/deactivate/` | غیرفعال‌سازی میز و لغو نشست‌های فعال آن |
| POST | `/api/v1/management/tables/{table_id}/qr/rotate/` | صدور QR جدید و بی‌اعتبارکردن توکن QR قبلی همان میز |
| POST | `/api/v1/management/tables/{table_id}/qr/revoke/` | ابطال QR همان میز بدون لغو نشست فعال میز |
| POST | `/api/v1/management/tables/qr/revoke-all/` | ابطال همه QRهای صادرشده؛ نشست‌های فعال میزها را لغو نمی‌کند. |

کد دسترسی و توکن خام QR فقط هنگام عملیات ایجاد/بازنشانی/Rotate برگردانده می‌شوند؛ مقدار Hash/Digest در دیتابیس نگهداری می‌شود. وضعیت QR در پاسخ فهرست با `qr_status` و `qr_token_expires_at` قابل بررسی است.

## شناسایی میز و نشست مشتری — `tables`

| روش | مسیر کامل | کاربرد | دسترسی / ورودی مهم |
|---|---|---|---|
| POST | `/api/v1/tables/qr/resolve/` | اعتبارسنجی توکن QR و ایجاد `TableSession` | عمومی؛ بدنه شامل `token` |
| POST | `/api/v1/tables/manual/verify/` | اعتبارسنجی شماره میز و کد دسترسی و ایجاد نشست | عمومی؛ بدنه شامل `table_number` و `access_code`؛ دارای Rate Limit |
| GET | `/api/v1/tables/sessions/current/` | دریافت خلاصه نشست میز فعلی | هدر `X-Table-Session` |
| DELETE | `/api/v1/tables/sessions/current/` | ابطال نشست میز فعلی | هدر `X-Table-Session` |
| POST | `/api/v1/tables/sessions/current/attach-customer/` | اتصال مشتری احراز‌شده به نشست میز | Bearer Access Token + `X-Table-Session` |

توکن نشست میز با هدر `X-Table-Session` ارسال می‌شود و جایگزین احراز هویت مشتری نیست. عمر پیش‌فرض نشست میز چهار ساعت (`14400` ثانیه) و عمر پیش‌فرض QR سی روز (`2592000` ثانیه) است؛ این دو مستقل‌اند.

## سفارش‌ها — `orders`

| روش | مسیر کامل | کاربرد | دسترسی / Header |
|---|---|---|---|
| POST | `/api/v1/orders/checkout/` | اعتبارسنجی سبد و ساخت Order و Payment | مشتری احراز‌شده + `X-Table-Session` + `Idempotency-Key` |
| GET | `/api/v1/orders/` | فهرست سفارش‌های مشتری فعلی | Bearer Access Token؛ فقط سفارش‌های همان مشتری |
| GET | `/api/v1/orders/{order_id}/` | جزئیات سفارش متعلق به مشتری فعلی | Bearer Access Token؛ شناسه UUID |
| GET | `/api/v1/orders/kitchen/` | صف سفارش‌های پرداخت‌شده و تاریخچه تحویل همان روز | نقش `KITCHEN` یا `MANAGER` در Backend |
| PATCH | `/api/v1/orders/kitchen/items/{item_id}/status/` | تغییر وضعیت آماده‌سازی یک OrderItem | نقش `KITCHEN` یا `MANAGER`؛ بدنه شامل `status` |
| GET | `/api/v1/orders/service/ready/` | دریافت سفارش‌های آماده تحویل | نقش `SERVICE` یا `MANAGER` در Backend |
| POST | `/api/v1/orders/service/orders/{order_id}/deliver/` | ثبت تحویل سفارش READY و تکمیل آن | نقش `SERVICE` یا `MANAGER`؛ شناسه UUID |

در Checkout، Backend قیمت غذا و افزودنی‌ها را از دیتابیس محاسبه می‌کند؛ مبلغ ارسالی از Frontend مرجع محاسبه نیست. `Idempotency-Key` برای جلوگیری از ایجاد Checkout تکراری الزامی است. همه آیتم‌ها باید READY باشند تا تحویل نهایی ثبت شود.

## پرداخت — `payments`

| روش | مسیر کامل | کاربرد | دسترسی / نکته |
|---|---|---|---|
| POST | `/api/v1/payments/{payment_id}/request/` | ایجاد یا ادامه `PaymentAttempt` و دریافت URL پرداخت زرین‌پال | مشتری احراز‌شده و مالک Payment؛ شناسه UUID |
| GET | `/api/v1/payments/zarinpal/callback/` | دریافت پارامترهای `Authority` و `Status`، Verify سمت سرور و Redirect به Frontend | Callback درگاه؛ عمومی از نظر JWT، اما نتیجه فقط با Verify سرور معتبر است. |

Callback فعلی مسیر بازگشت GET زرین‌پال است؛ مسیر عمومی Webhook یا API مستقل Refund در این Snapshot ثبت نشده است. در صورت نامشخص‌بودن نتیجه ارتباط با درگاه، Payment به وضعیت `UNKNOWN` می‌رود و Retry بدون تطبیق نتیجه مجاز نیست.

## مسیرهای ثبت‌نشده / قابلیت‌های API موجود نیستند

موارد زیر در URL configuration این Snapshot ثبت نشده‌اند و نباید به‌عنوان API فعال معرفی شوند:

- `/api/v1/customers/me/`
- `/api/v1/orders/{order_id}/invoice/`
- `/api/v1/orders/{order_id}/cancellation-requests/`
- `/api/v1/payments/webhooks/{provider}/`
- `/api/v1/payments/{payment_id}/status/`
- API مستقل Refund
- API مستقل مدیریت مواد اولیه (`Ingredient`)؛ مدیریت مواد اولیه در Django Admin انجام می‌شود.
- API پنل مدیریت برای جست‌وجو/عملیات مدیریتی سفارش‌ها

## فایل‌های مرجع پیاده‌سازی

- Root URL configuration: `backend/config/urls.py`
- Authentication: `backend/apps/customer_auth/urls.py`
- Management namespace: `backend/apps/management/urls.py`
- Table access: `backend/apps/tables/urls.py`
- Orders: `backend/apps/orders/urls.py`
- Payments: `backend/apps/payments/urls.py`
- Catalog: `backend/apps/catalog/urls.py`
- Public restaurant settings: `backend/apps/restaurant_settings/urls.py`
