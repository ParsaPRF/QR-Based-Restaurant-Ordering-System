# طرح API — مسیرهای فعلی Runtime

**پیشوند API:** `/api/v1/`
**مرجع مسیرها:** `backend/config/urls.py` و `urls.py` هر App در Backend.

این سند فقط Routeهایی را فهرست می‌کند که در Django ثبت شده‌اند؛ فهرست قابلیت‌های پیشنهادی آینده نیست. جزئیات دقیق فیلدهای Request/Response در Serializerهای Backend قرار دارد.

## مرجع تولیدشده OpenAPI (فقط محیط توسعه)

Backend با استفاده از `drf-spectacular`، Schema از نوع OpenAPI را بر اساس پیکربندی API در Django و Annotationهای Schema تولید می‌کند. وقتی `DJANGO_DEBUG=True` باشد، مسیرهای زیر روی Host برنامه ثبت می‌شوند:

| منبع | مسیر | کاربرد |
|---|---|---|
| OpenAPI Schema | `/api/schema/` | Schema تولیدشده API |
| Swagger UI | `/api/docs/` | مشاهده تعاملی API و آزمایش درخواست‌ها |
| ReDoc | `/api/redoc/` | مرجع خوانا و مستند API |

نمونه Environment داکر از `APP_PORT=8080` استفاده می‌کند؛ محیط محلی بررسی‌شده در این شاخه از پورت `8082` استفاده کرد. در نشانی مرورگر مقدار واقعی `APP_PORT` را قرار بده (برای مثال `http://localhost:8082/api/docs/`). این Routeها عمداً داخل شرط `DEBUG` در Django ثبت شده‌اند؛ بنابراین با `DJANGO_DEBUG=False` در دسترس نیستند و نباید به‌عنوان Endpoint عمومی Production معرفی شوند.

Schema تولیدشده مکمل این فهرست است: برای تعریف دقیق Operationها و ساختار Request/Response از آن استفاده کن و این سند را به‌عنوان نمای خلاصه و دستی مسیرها در نظر بگیر.

## Catalog — عمومی

| روش | مسیر | کاربرد | دسترسی |
|---|---|---|---|
| GET | `/catalog/menu/` | دریافت دسته‌بندی‌های فعال و اقلام قابل نمایش منو، همراه با افزودنی‌ها و مواد اولیه فعال هر غذا | عمومی |
| GET | `/catalog/items/{id}/` | دریافت جزئیات یک غذای قابل نمایش، افزودنی‌های مجاز و مواد اولیه فعال آن | عمومی |

هر دو Endpoint مواد اولیه را در فیلد `ingredients` هر غذا برمی‌گردانند. اطلاعات هر ماده اولیه شامل `id`، `name`، `slug`، `description`، `image_url`، `quantity`، `unit` و `is_optional` است. مواد اولیه غیرفعال در پاسخ عمومی حذف می‌شوند. برای مدیریت مواد اولیه Endpoint عمومی یا مستقل جدیدی اضافه نشده است؛ مدیریت آن‌ها از طریق Django Admin انجام می‌شود.

## Restaurant Settings — عمومی

| روش | مسیر | کاربرد | دسترسی |
|---|---|---|---|
| GET | `/restaurant/public-info/` | دریافت اطلاعات عمومی و تنظیمات نمایشی پروفایل رستوران | عمومی (`AllowAny`) |

مسیر کامل Runtime: `/api/v1/restaurant/public-info/`.

## Tables

| روش | مسیر | کاربرد | دسترسی / Header |
|---|---|---|---|
| POST | `/tables/qr/resolve/` | Resolve کردن Token QR و ایجاد TableSession | عمومی؛ Body شامل `token` |
| POST | `/tables/manual/verify/` | بررسی شماره میز و کد دسترسی شش‌رقمی و ایجاد نشست | عمومی؛ دارای Rate Limit |
| GET | `/tables/sessions/current/` | دریافت خلاصه نشست فعلی | `X-Table-Session` |
| DELETE | `/tables/sessions/current/` | ابطال نشست فعلی میز | `X-Table-Session` |
| POST | `/tables/sessions/current/attach-customer/` | اتصال مشتری احراز‌شده به نشست میز | Bearer Token مشتری + `X-Table-Session` |

توکن خام QR و TableSession فقط هنگام ایجاد برگردانده می‌شود و دیتابیس Digest آن را نگه می‌دارد. نشست میز جایگزین احراز هویت مشتری نیست.

## Customer Auth

| روش | مسیر | کاربرد | دسترسی / حفاظت |
|---|---|---|---|
| GET | `/customer-auth/csrf/` | تنظیم CSRF Cookie و دریافت CSRF Token | عمومی |
| POST | `/customer-auth/otp/request/` | درخواست OTP | عمومی + CSRF + Rate Limit در Redis |
| POST | `/customer-auth/otp/verify/` | اعتبارسنجی OTP و صدور Access JWT و Refresh Cookie | عمومی + CSRF + محدودیت تلاش |
| POST | `/customer-auth/token/refresh/` | چرخش Refresh Token و صدور Access Token جدید | HttpOnly Refresh Cookie + CSRF |
| POST | `/customer-auth/logout/` | ابطال نشست فعلی Access/Refresh | احراز‌شده + CSRF |
| POST | `/customer-auth/logout/all/` | ابطال همه نشست‌ها با افزایش Token Version | احراز‌شده + CSRF |
| GET | `/customer-auth/staff/me/` | دریافت نقش و مشخصات حساب کارکنان | Bearer Token؛ نقش CUSTOMER پاسخ 403 می‌گیرد |

سیاست فعلی Token: Access برابر ۱۰ دقیقه، Refresh برابر هفت روز، Rotation و Blacklist فعال. Access JWT فقط در حافظه Frontend نگهداری می‌شود. Refresh Token در Cookie از نوع HttpOnly و محدود به مسیر Customer Auth قرار می‌گیرد. CSRF Token در Header با نام `X-CSRFToken` ارسال می‌شود.

## Orders

| روش | مسیر | کاربرد | دسترسی / Header |
|---|---|---|---|
| POST | `/orders/checkout/` | اعتبارسنجی Cart و ساخت Order مستقل و Payment | Bearer مشتری، `X-Table-Session` و `Idempotency-Key` |
| GET | `/orders/` | فهرست سفارش‌های متعلق به مشتری فعلی | Bearer مشتری |
| GET | `/orders/{order_id}/` | جزئیات سفارشی که متعلق به مشتری فعلی است | Bearer مشتری |
| GET | `/orders/kitchen/` | سفارش‌های پرداخت‌شده فعال و سفارش‌های تحویل‌شده امروز | نقش `KITCHEN` یا `MANAGER` |
| PATCH | `/orders/kitchen/items/{item_id}/status/` | تغییر وضعیت آماده‌سازی یک آیتم | نقش `KITCHEN` یا `MANAGER` |
| GET | `/orders/service/ready/` | فهرست سفارش‌های آماده تحویل | نقش `SERVICE` یا `MANAGER` |
| POST | `/orders/service/orders/{order_id}/deliver/` | ثبت تحویل سفارش READY و تکمیل آن | نقش `SERVICE` یا `MANAGER` |

Body مربوط به Checkout شامل `items` با فیلدهای `menu_item_id`، `quantity` و `addons` اختیاری شامل `addon_id` و `quantity` است؛ `customer_note` نیز اختیاری است. محاسبه قیمت فقط در Backend انجام می‌شود. استفاده دوباره از Idempotency Key با Payload متفاوت رد می‌شود. Kitchen مجاز به تکمیل/تحویل سفارش نیست؛ وضعیت کلی Order پس از READY شدن همه آیتم‌ها READY می‌شود و Service تحویل نهایی را ثبت می‌کند.

## Payments — زرین‌پال

| روش | مسیر | کاربرد | دسترسی |
|---|---|---|---|
| POST | `/payments/{payment_id}/request/` | ساخت یا ادامه PaymentAttempt زرین‌پال و برگرداندن Payment URL | مشتری احراز‌شده و مالک پرداخت |
| GET | `/payments/zarinpal/callback/` | دریافت بازگشت درگاه (`Authority` و `Status`)، Verify سمت سرور و Redirect به نتیجه Frontend | Callback عمومی؛ Authority در سرور پیدا و Verify می‌شود |

Callback فعلی، مسیر GET مخصوص بازگشت زرین‌پال است؛ Generic Webhook با مسیر `/webhooks/{provider}/` نیست. Redirect مرورگر به‌تنهایی اثبات پرداخت موفق نیست.

## API مدیریت — مسیرهای فعلی Runtime (فقط مدیر)

پنل مدیر React در مسیر `/management` قرار دارد و Namespace مربوط به API آن `/api/v1/management/` است. تمام Endpointهای این بخش به Bearer Access Token یک حساب فعال با `staff_role=MANAGER` نیاز دارند؛ Backend مجوز مشترک `IsManager` را enforce می‌کند. Route Guard در Frontend جایگزین مجوز سمت سرور نیست.

فقط تجمیع Dashboard مالکیت App `management` را دارد. Viewها و منطق تغییر داده مربوط به Catalog، Tables، Staff و Restaurant Settings در Domainهای مالک خودشان قرار دارند و از طریق `backend/apps/management/urls.py` زیر Namespace یکپارچه ثبت می‌شوند.

### Dashboard

| روش | مسیر | کاربرد |
|---|---|---|
| GET | `/api/v1/management/dashboard/` | دریافت خواندنی شمارنده‌های عملیاتی و وضعیت ساعت کاری رستوران |

Dashboard آمار عملیاتی و وضعیت تنظیمات را برمی‌گرداند و معیار درآمد ارائه نمی‌کند.

### تنظیمات رستوران

| روش | مسیر | کاربرد |
|---|---|---|
| GET, PATCH | `/api/v1/management/settings/` | دریافت و ویرایش پروفایل برند، تصاویر، اطلاعات تماس، ساعات کاری، منطقه زمانی و وضعیت پذیرش سفارش |

این Endpoint رکورد Singleton در Domain `restaurant_settings` را مدیریت می‌کند و فقط برای مدیر فعال با `staff_role=MANAGER` قابل دسترسی است. متن و تنظیمات عملیاتی با JSON و تصویرها با `multipart/form-data` قابل ارسال‌اند. فیلدهای `clear_logo`، `clear_hero_image` و `clear_about_image` حذف تصویر فعلی را درخواست می‌کنند. پاسخ شامل URLهای فقط‌خواندنی تصویر و `currently_accepting_orders` است. API عمومی `/api/v1/restaurant/public-info/` همچنان فقط فیلدهای عمومی را برمی‌گرداند و اطلاعات عملیاتی را افشا نمی‌کند.

اعتبار Timezone و `opening_time < closing_time` در Backend بررسی می‌شود. ساعات عبوری از نیمه‌شب در MVP پشتیبانی نمی‌شوند. `orders_enabled` فقط اجازه کلی پذیرش را کنترل می‌کند؛ پذیرش واقعی Checkout علاوه بر آن به قرارداشتن زمان محلی در بازه کاری وابسته است.

### Catalog

| روش | مسیر | کاربرد |
|---|---|---|
| GET, POST | `/api/v1/management/catalog/categories/` | فهرست یا ایجاد دسته‌بندی |
| GET, PATCH | `/api/v1/management/catalog/categories/{id}/` | دریافت یا ویرایش جزئی دسته‌بندی |
| GET, POST | `/api/v1/management/catalog/items/` | فهرست یا ایجاد غذای منو |
| GET, PATCH | `/api/v1/management/catalog/items/{id}/` | دریافت یا ویرایش جزئی غذای منو |

API مدیریت Catalog در نسخه فعلی دسته‌بندی، غذا و موجودیت اصلی AddOn را پوشش می‌دهد. برای AddOn این مسیرها ثبت شده‌اند:

| روش | مسیر | کاربرد |
|---|---|---|
| GET, POST | `/api/v1/management/catalog/addons/` | فهرست، جست‌وجو، فیلتر وضعیت و ایجاد AddOn |
| GET, PATCH | `/api/v1/management/catalog/addons/{id}/` | دریافت و ویرایش نام، توضیح و فعال‌بودن AddOn |

در Serializer غذا، `addon_links` یک ورودی Write-only است و برای هر سطر `addon_id`، `price`، `is_available` و `sort_order` می‌پذیرد. خروجی Read-only این ارتباط با فیلد `addons` ارائه می‌شود. قیمت به `MenuItemAddon.price` تعلق دارد؛ بنابراین یک AddOn واحد می‌تواند برای دو غذای متفاوت قیمت متفاوت داشته باشد. حذف یک پیوند از ورودی به‌معنی حذف فیزیکی رکورد تاریخی نیست و پیوند قبلی غیرفعال می‌شود تا OrderItemAddonهای تاریخی حفظ شوند.

مدیریت مواد اولیه (`Ingredient`) و ارتباط مواد اولیه با غذا هنوز CRUD کامل در پنل React ندارد و در حال حاضر از Django Admin انجام می‌شود. فیلد `ingredients` در خروجی غذا Read-only است؛ وجود آن به‌معنی API نوشتن مواد اولیه نیست.

### ایجاد و مدیریت کارکنان

| روش | مسیر | کاربرد |
|---|---|---|
| GET, POST | `/api/v1/management/staff/` | فهرست یا ایجاد حساب کارکنان `KITCHEN` و `SERVICE` |
| GET, PATCH | `/api/v1/management/staff/{user_id}/` | دریافت یا ویرایش جزئی یک حساب کارکنان مجاز |

فهرست از فیلترهای سمت سرور `search`، `staff_role` و `is_active` و Pagination با `page` و `page_size` پشتیبانی می‌کند. Body ایجاد حساب شامل `phone_number`، `first_name`، `last_name` و `staff_role` است؛ نقش مجاز فقط `KITCHEN` یا `SERVICE` است. یکتایی شماره در کل رکوردهای `identity.User` بررسی می‌شود. شماره تکراری پاسخ `409 Conflict` می‌گیرد و حساب CUSTOMER به Staff تبدیل نمی‌شود.

حساب جدید فعال است و در ابتدا `phone_verified_at=null` دارد. کارمند باید پس از Provision شدن همان شماره را از طریق جریان OTP موجود تأیید کند. PATCH فقط فیلدهای `first_name`، `last_name`، `staff_role` با مقادیر `KITCHEN`/`SERVICE` و `is_active` را می‌پذیرد. شماره موبایل، `is_staff`، `is_superuser`، Permissionهای Django، حساب مدیر و حساب خود مدیر در دامنه این API نیستند. تغییر نقش یا فعال‌بودن با سازوکار Token Version نشست‌های قبلی را باطل می‌کند. عملیات حذف فیزیکی وجود ندارد.

### مدیریت میز و چرخه عمر QR

| روش | مسیر | کاربرد |
|---|---|---|
| GET, POST | `/api/v1/management/tables/` | فهرست میزها یا ایجاد میز (همراه با صدور کد دسترسی اولیه و QR) |
| GET, PATCH | `/api/v1/management/tables/{table_id}/` | دریافت میز یا تغییر شماره میز |
| POST | `/api/v1/management/tables/{table_id}/access-code/` | جایگزینی کد دستی شش‌رقمی |
| POST | `/api/v1/management/tables/{table_id}/activate/` | فعال‌سازی میز |
| POST | `/api/v1/management/tables/{table_id}/deactivate/` | غیرفعال‌سازی میز و ابطال نشست‌های فعال آن |
| POST | `/api/v1/management/tables/{table_id}/qr/rotate/` | صدور QR جدید و بی‌اعتبارکردن توکن قبلی |
| POST | `/api/v1/management/tables/{table_id}/qr/revoke/` | ابطال QR یک میز |
| POST | `/api/v1/management/tables/qr/revoke-all/` | ابطال همه توکن‌های QR ذخیره‌شده میزها |

فهرست میزها فیلترهای `search` و `is_active` و پارامترهای `page` و `page_size` را می‌پذیرد و `count`، `next`، `previous` و `results` را برمی‌گرداند. `ManagementTableRead` شامل شناسه و شماره میز، وضعیت فعال‌بودن میز، `has_qr_code`، `qr_status`، `qr_token_expires_at`، وجود کد دسترسی، تعداد نشست‌های فعال و زمان‌های ایجاد/به‌روزرسانی است. مقدار `qr_status` یکی از `active`، `expired` یا `inactive` است و فقط وضعیت خود توکن QR را توصیف می‌کند؛ با `is_active` میز یکسان نیست. میز غیرفعال حتی با QR منقضی‌نشده نیز Resolve نمی‌شود.

ایجاد میز، شماره یک تا سه‌رقمی و `access_code` شش‌رقمی می‌پذیرد. میز ساخته می‌شود، Hash کد دسترسی ذخیره می‌شود، QR صادر می‌شود و پاسخ شامل اطلاعات میز و مقادیر یک‌باره `access_code`، `qr_url` و `qr_code_data_url` است. Rotate کردن QR اطلاعات میز و URL/تصویر QR جدید را برمی‌گرداند. بازنشانی کد دسترسی فقط اطلاعات میز و کد جدید را برمی‌گرداند و QR را Rotate نمی‌کند. کد خام و URL/تصویر QR در پاسخ‌های بعدی فهرست و جزئیات ارائه نمی‌شوند.

توکن QR با `secrets.token_urlsafe(32)` تولید می‌شود. فقط SHA-256 Digest و فیلد `qr_token_expires_at` در دیتابیس نگهداری می‌شوند. مدت اعتبار پیش‌فرض ۳۰ روز (`TABLE_QR_TOKEN_TTL_SECONDS=2592000`) است و مقدار تنظیم‌شده باید بزرگ‌تر از صفر باشد. این مقدار مستقل از `TABLE_SESSION_TTL_SECONDS` (پیش‌فرض چهار ساعت) است. Resolve کردن QR در Backend علاوه بر بررسی Digest، الزام می‌کند `qr_token_expires_at` از زمان فعلی آینده‌تر باشد و سپس فعال‌بودن میز را بررسی می‌کند. توکن منقضی یا باطل‌شده نمی‌تواند نشست جدید میز ایجاد کند.

Migration با نام `tables.0002_restauranttable_qr_token_expires_at` فیلد انقضا را اضافه می‌کند و برای QRهایی که هنگام اجرای Migration از قبل وجود داشته‌اند، بر اساس TTL پیکربندی‌شده همان زمان، تاریخ انقضا تعیین می‌کند. تغییر Environment در آینده روی QRهای صادرشده قبلی اثر بازنگرانه ندارد؛ فقط QRهای جدید یا Rotate‌شده از مقدار جدید استفاده می‌کنند. برای تمدید QR قبلی باید آن را Rotate کرد.

ابطال QR یک میز، ابطال سراسری و Rotate کردن QR، رکوردهای `TableSession` فعال را باطل نمی‌کنند. غیرفعال‌سازی میز عملیات جداگانه‌ای است و نشست‌های فعال آن را باطل می‌کند. پاسخ ابطال سراسری شامل `revoked_count` و `revoked_at` است و QR جایگزین تولید نمی‌کند.

### صفحات مدیریت که هنوز پیاده‌سازی نشده‌اند

صفحه `/management/orders` هنوز پیاده‌سازی نشده و API جست‌وجوی سفارش مدیر ثبت نشده است. صفحه `/management/settings` و API خواندن/ویرایش تنظیمات رستوران در Runtime پیاده‌سازی شده‌اند.

## مسیرهایی که فعلاً ثبت نشده‌اند

مسیرهای زیر در نسخه‌های قدیمی طرح API دیده می‌شدند، اما در URLهای فعلی Django وجود ندارند؛ فعلاً نباید Client بر اساس آن‌ها نوشته شود:

- `/customers/me/`
- `/orders/{order_id}/invoice/`
- `/orders/{order_id}/cancellation-requests/`
- `/payments/webhooks/{provider}/`
- `/payments/{payment_id}/status/`
- Route مستقل جزئیات سفارش آشپزخانه زیر `/staff/kitchen/`
- هر Route مربوط به Refund

`CancellationRequest` و `Refund` در Runtime فعلی پیاده‌سازی نشده‌اند. برای جزئیات [وضعیت پیاده‌سازی](../02-requirements/implementation-status.fa.md) را ببین.
