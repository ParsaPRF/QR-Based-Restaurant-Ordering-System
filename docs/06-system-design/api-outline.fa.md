# طرح API — مسیرهای فعلی Runtime

**پیشوند API:** `/api/v1/`
**مرجع مسیرها:** `backend/config/urls.py` و `urls.py` هر App در Backend.

این سند فقط Routeهایی را فهرست می‌کند که در Django ثبت شده‌اند؛ فهرست قابلیت‌های پیشنهادی آینده نیست. جزئیات دقیق فیلدهای Request/Response در Serializerهای Backend قرار دارد.

## Catalog — عمومی

| روش | مسیر | کاربرد | دسترسی |
|---|---|---|---|
| GET | `/catalog/menu/` | دریافت دسته‌بندی‌های فعال و اقلام قابل نمایش منو، همراه با افزودنی‌ها و مواد اولیه فعال هر غذا | عمومی |
| GET | `/catalog/items/{id}/` | دریافت جزئیات یک غذای قابل نمایش، افزودنی‌های مجاز و مواد اولیه فعال آن | عمومی |

هر دو Endpoint مواد اولیه را در فیلد `ingredients` هر غذا برمی‌گردانند. اطلاعات هر ماده اولیه شامل `id`، `name`، `slug`، `description`، `image_url`، `quantity`، `unit` و `is_optional` است. مواد اولیه غیرفعال در پاسخ عمومی حذف می‌شوند. برای مدیریت مواد اولیه Endpoint عمومی یا مستقل جدیدی اضافه نشده است؛ مدیریت آن‌ها از طریق Django Admin انجام می‌شود.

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
