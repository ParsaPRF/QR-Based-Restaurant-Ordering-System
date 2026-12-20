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

در Docker Demo با پورت پیش‌فرض، نشانی‌های مرورگر `http://localhost:8080/api/docs/` و `http://localhost:8080/api/redoc/` هستند. اگر مقدار `APP_PORT` متفاوت است، `8080` را با همان مقدار جایگزین کن. این Routeها عمداً داخل شرط `DEBUG` در Django ثبت شده‌اند؛ بنابراین با `DJANGO_DEBUG=False` در دسترس نیستند و نباید به‌عنوان Endpoint عمومی Production معرفی شوند.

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

## API هدف مدیریت (پیشنهادی؛ هنوز در Runtime ثبت نشده)

مسیرهای زیر قرارداد هدف پنل React در `/management` هستند، نه Endpointهای قابل استفاده فعلی. ثبت آن‌ها باید همراه پیاده‌سازی هر Domain و به‌روزرسانی این سند انجام شود.

| روش / خانواده مسیر | مالک Backend پیشنهادی | کاربرد | دسترسی هدف |
|---|---|---|---|
| `GET /management/dashboard/` | App جدید `management` | آمار تجمیعی و وضعیت عملیاتی | `MANAGER` |
| `/management/catalog/...` | `catalog/management_api/` | دسته‌بندی، غذا، ماده اولیه، افزودنی و ارتباط‌ها | `MANAGER` |
| `/management/tables/...` | `tables/management_api/` | میز، فعال/غیرفعال‌سازی، کد دسترسی و QR | `MANAGER` |
| `/management/staff/...` | `identity/management_api/` | حساب‌های عملیاتی و نقش کارکنان | `MANAGER` با محدودیت Least Privilege |
| `/management/orders/...` | `orders/management_api/` | جست‌وجو و مشاهده سفارش‌ها | `MANAGER` |
| `/management/settings/...` | `restaurant_settings/management_api/` | اطلاعات و تنظیمات رستوران | `MANAGER` |

پیشوند کامل همه مسیرها `/api/v1` است. فقط Dashboard در App `management` پیاده‌سازی می‌شود؛ View و Serializer و منطق تغییر داده برای سایر خانواده‌ها در Domain مالک خودشان می‌ماند. `management/urls.py` فقط آن‌ها را زیر Namespace یکپارچه متصل می‌کند.

**احراز هویت:** ورود از OTP/JWT فعلی و پروفایل `GET /customer-auth/staff/me/` استفاده می‌کند؛ حساب Manager باید پیشاپیش Provision شده و فعال باشد و Frontend فقط `staff_role=MANAGER` را می‌پذیرد. تمام Endpointهای این جدول باید مجوز `MANAGER` را سمت Backend enforce کنند.

### قرارداد پیشنهادی Staff Provisioning

مسیرهای زیر طراحی پیشنهادی‌اند و هنوز در Runtime ثبت نشده‌اند. همه آن‌ها به Bearer JWT حساب فعال `MANAGER` و Permission مشترک `IsManager` نیاز دارند.

| روش | مسیر پیشنهادی | کاربرد |
|---|---|---|
| GET | `/api/v1/management/staff/` | فهرست حساب‌های `KITCHEN` و `SERVICE` با جست‌وجو، فیلتر و Pagination سمت سرور |
| POST | `/api/v1/management/staff/` | ایجاد حساب عملیاتی جدید برای شماره استفاده‌نشده |
| GET | `/api/v1/management/staff/{user_id}/` | جزئیات یک حساب کارکنان مجاز |
| PATCH | `/api/v1/management/staff/{user_id}/` | ویرایش نام، نام خانوادگی، نقش مجاز یا وضعیت فعال‌بودن |

**POST — ورودی ایجاد حساب:** `phone_number`، `first_name`، `last_name` و `staff_role`؛ مقدار `staff_role` فقط `KITCHEN` یا `SERVICE` است. Backend یکتایی شماره را در کل `identity.User` بررسی می‌کند. حساب جدید با `is_active=true` و `phone_verified_at=null` ایجاد می‌شود؛ Password یا Credential جداگانه تولید/برگردانده نمی‌شود. پاسخ موفق `201 Created`، شناسه و مشخصات حساب ایجادشده و وضعیت تأییدنشده شماره را برمی‌گرداند.

اگر شماره به هر حسابی با هر نقشی تعلق داشته باشد، پاسخ `409 Conflict` داده می‌شود و هیچ حسابی تبدیل یا تغییر نمی‌کند. به‌ویژه حساب `CUSTOMER` از طریق این API به Staff ارتقا نمی‌یابد. کارمند باید پس از Provision شدن، OTP موجود را تأیید کند؛ سرویس فعلی `phone_verified_at` را روی همان حساب ثبت می‌کند و سپس پروفایل Staff قابل دریافت است. بنابراین کارمند باید پیش از اولین درخواست OTP توسط این فرایند Provision شده باشد.

**GET فهرست و جزئیات:** QuerySet سمت Backend باید از ابتدا به نقش‌های `KITCHEN` و `SERVICE` محدود شود؛ فیلترهای پیشنهادی `search`، `staff_role` و `is_active` همراه Pagination هستند. حساب `CUSTOMER`، `MANAGER` یا حساب خود مدیر نباید از طریق این API قابل مشاهده باشد. دسترسی به شناسه‌ای خارج از این دامنه باید مانند مورد ناموجود پاسخ داده شود.

**PATCH — فیلدهای مجاز:** فقط `first_name`، `last_name`، `staff_role` با مقادیر `KITCHEN`/`SERVICE` و `is_active` از نوع Boolean. `phone_number`، `is_staff`، `is_superuser` و Permissionهای Django قابل تغییر نیستند. تغییر نقش یا `is_active` باید `token_version` را افزایش دهد تا Access/Refreshهای قبلی قابل استفاده مجدد نباشند.

**چرخه عمر:** حذف فیزیکی حساب در این قرارداد وجود ندارد؛ خروج کارمند از عملیات با `PATCH is_active=false` انجام می‌شود. فعال‌سازی مجدد نیز باید `token_version` را افزایش دهد تا نشست‌های قدیمی دوباره معتبر نشوند. تغییر شماره موبایل در این API مجاز نیست و در صورت نیاز به فرایند جداگانه تغییر شماره و OTP نیاز دارد.

**خطاهای مورد انتظار:** `400` برای ورودی/نقش نامعتبر، `401` برای نبود یا نامعتبر بودن احراز هویت، `403` برای نقش غیرمدیر یا حساب غیرفعال، `404` برای حساب خارج از دامنه Staff، و `409` برای شماره از قبل ثبت‌شده. جزئیات دقیق Schema، نام فیلدهای Pagination و متن خطا در زمان پیاده‌سازی نهایی می‌شود.

برای مسیرهای دقیق CRUD سایر Domainها، روش‌های HTTP، فیلدهای Serializer، Pagination و رفتار خطا باید هنگام طراحی همان Domain قرارداد جداگانه ثبت شود؛ جزئیات پیاده‌سازی‌نشده نباید به‌عنوان مسیر Runtime معرفی شوند.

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
