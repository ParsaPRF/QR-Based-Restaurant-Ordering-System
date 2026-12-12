# طرح اولیه API (API Outline)

این سند Endpointهای سطح بالا را مشخص می‌کند؛ قرارداد Request/Response، Status Codeها، Permissionها و Schema نهایی باید با OpenAPI و در حین پیاده‌سازی تکمیل شوند.

**Base path پیشنهادی:** `/api/v1/`
**Format:** REST/JSON
**Transport در Production:** HTTPS

## ۱. میزها و کاتالوگ عمومی

تمام مسیرهای زیر نسبت به Base Path برابر با `/api/v1/` هستند.

### Tables

| Method | Endpoint | کاربرد | دسترسی |
|---|---|---|---|
| POST | `/tables/qr/resolve/` | اعتبارسنجی توکن QR و ایجاد نشست ناشناس میز | عمومی |
| POST | `/tables/manual/verify/` | بررسی شماره میز و کد دسترسی دستی و ایجاد نشست | عمومی + محدودیت نرخ درخواست Redis |
| GET | `/tables/sessions/current/` | دریافت نشست فعلی میز | Header با نام `X-Table-Session` |
| DELETE | `/tables/sessions/current/` | ابطال نشست فعلی میز | Header با نام `X-Table-Session` |
| POST | `/tables/sessions/current/attach-customer/` | اتصال نشست فعلی میز به مشتری احراز هویت‌شده | مشتری + Header با نام `X-Table-Session` |

#### درخواست تأیید QR

Request Body:

`{"token": "<qr-token>"}`

در صورت موفقیت، پاسخ HTTP `201 Created` برگردانده می‌شود. پاسخ شامل خلاصه میز، خلاصه نشست و مقدار خام `table_session_token` است.

توکن خام نشست فقط هنگام ایجاد نشست برگردانده می‌شود. در دیتابیس تنها هش آن ذخیره می‌شود.

خطاهای احتمالی:

- `404 Not Found`: توکن QR نامعتبر است.
- `409 Conflict`: میز غیرفعال یا غیرقابل استفاده است.

#### درخواست تأیید دستی میز

Request Body:

`{"table_number": "12", "access_code": "123456"}`

در صورت موفقیت، ساختار پاسخ مشابه تأیید QR است.

خطاهای احتمالی:

- `400 Bad Request`: شماره میز یا کد دسترسی نامعتبر است.
- `409 Conflict`: میز غیرفعال یا غیرقابل استفاده است.
- `429 Too Many Requests`: تعداد تلاش‌ها از محدودیت مجاز عبور کرده است؛ پاسخ شامل Header با نام `Retry-After` است.
- `503 Service Unavailable`: سرویس محدودکننده درخواست مبتنی بر Redis در دسترس نیست.

#### سیاست محدودسازی درخواست تأیید دستی

این Endpoint سه محدودیت مستقل در هر بازه ۱۵ دقیقه‌ای اعمال می‌کند:

| محدوده | حداکثر درخواست |
|---|---:|
| ترکیب میز و IP | ۵ |
| هر میز، از تمام IPها | ۵۰ |
| هر IP، برای تمام میزها | ۵۰ |

هر درخواست تأییدی که از محدودکننده مجوز بگیرد، مستقل از معتبر یا نامعتبر بودن اطلاعات ورودی، سهمیه مصرف می‌کند. درخواست‌های ردشده توسط محدودکننده هیچ شمارنده‌ای را افزایش نمی‌دهند.

بررسی تمام محدودیت‌ها و افزایش شمارنده‌ها در یک Lua Script واحد و به‌صورت اتمیک انجام می‌شود. اگر چند محدودیت هم‌زمان نقض شوند، مقدار `Retry-After` بر اساس بیشترین TTL باقی‌مانده میان محدودیت‌های نقض‌شده محاسبه می‌شود.

#### درخواست‌های Table Session

کلاینت باید توکن خام نشست را در Header با نام `X-Table-Session` ارسال کند.

درخواست `GET /tables/sessions/current/` خلاصه نشست فعلی را برمی‌گرداند.

درخواست `DELETE /tables/sessions/current/` نشست فعلی را باطل می‌کند و در صورت موفقیت HTTP `204 No Content` برمی‌گرداند.

در صورت نبودن اعتبارنامه نشست یا نامعتبر، منقضی یا باطل‌شدن آن، پاسخ HTTP `401 Unauthorized` برگردانده می‌شود.

#### اتصال Customer به TableSession

پس از احراز هویت موفق مشتری، کلاینت می‌تواند نشست فعلی میز را به حساب او متصل کند:

`POST /tables/sessions/current/attach-customer/`

این درخواست به هر دو مورد زیر نیاز دارد:

- Access Token معتبر مشتری در Header با ساختار `Authorization: Bearer`.
- توکن خام نشست میز در Header با نام `X-Table-Session`.

در صورت موفقیت، HTTP `200 OK` و خلاصه به‌روزشده نشست برگردانده می‌شود.

نشستی که قبلاً به مشتری دیگری متصل شده باشد، قابل انتقال به مشتری جدید نیست.

### کاتالوگ عمومی

| Method | Endpoint | کاربرد | دسترسی |
|---|---|---|---|
| GET | `/catalog/categories/` | دریافت دسته‌بندی‌های فعال | عمومی |
| GET | `/catalog/foods/` | دریافت غذاهای قابل نمایش | عمومی |
| GET | `/catalog/foods/{food_id}/` | دریافت جزئیات غذا و افزودنی‌های مجاز | عمومی |

مشاهده کاتالوگ مستقل از ایجاد نشست میز است. تأیید QR فقط زمینه میز را مشخص می‌کند و خودش اطلاعات کاتالوگ را دریافت نمی‌کند.

## ۲. دسترسی مشتری (Customer Access)

| Method | Endpoint | کاربرد | سطح دسترسی |
|---|---|---|---|
| GET | `/customer-auth/csrf/` | تنظیم CSRF Cookie و دریافت CSRF Token | عمومی |
| POST | `/customer-auth/otp/request/` | درخواست ارسال کد یک‌بارمصرف | عمومی + CSRF + محدودیت نرخ |
| POST | `/customer-auth/otp/verify/` | اعتبارسنجی OTP و صدور اعتبارنامه | عمومی + CSRF + کنترل تعداد تلاش |
| POST | `/customer-auth/token/refresh/` | چرخش Refresh Token و صدور Access Token جدید | Refresh Cookie + CSRF |
| POST | `/customer-auth/logout/` | باطل‌سازی نشست فعلی | مشتری (Bearer Access Token + CSRF) |
| POST | `/customer-auth/logout/all/` | باطل‌سازی تمام نشست‌های مشتری | مشتری (Bearer Access Token + CSRF) |
| GET | `/customers/me/` | دریافت اطلاعات حساب فعلی | مشتری |

### سیاست احراز هویت و مدیریت نشست

- احراز هویت به‌صورت Passwordless و مبتنی بر تأیید شماره تلفن با OTP انجام می‌شود.
- کد OTP شامل ۶ رقم است و پس از ۱۲۰ ثانیه منقضی می‌شود.
- برای اعتبارسنجی هر کد حداکثر ۵ تلاش مجاز است. درخواست مجدد کد نیز دارای فاصله زمانی ۶۰ ثانیه‌ای است.
- محدودیت درخواست OTP برابر با ۵ درخواست برای هر شماره تلفن و ۵۰ درخواست برای هر IP در بازه ۱۵ دقیقه است.
- پس از اعتبارسنجی موفق OTP، Access Token در Response برگردانده می‌شود و Refresh Token در یک Cookie با ویژگی HttpOnly قرار می‌گیرد.
- مدت اعتبار Access Token برابر ۱۰ دقیقه و Refresh Token برابر ۷ روز است.
- در عملیات Refresh موفق، Refresh Token جدید صادر و Refresh Token قبلی Blacklist می‌شود.
- Endpoint مربوط به `GET /customer-auth/csrf/`، CSRF Cookie را تنظیم کرده و مقدار `csrfToken` را برمی‌گرداند. درخواست‌های POST محافظت‌شده باید این مقدار را در Header با نام `X-CSRFToken` ارسال کنند.
- هر دو نوع Access و Refresh Token دارای مقدار `token_version` کاربر هستند. عملیات احراز هویت و Refresh، توکن‌هایی را که نسخه آن‌ها با نسخه فعلی کاربر تطابق ندارد، رد می‌کنند.
- در خروج از دستگاه فعلی، Access Token ارسالی با استفاده از `jti` باطل می‌شود. Refresh Token معتبر متعلق به همان کاربر نیز Blacklist و Cookie آن حذف می‌شود.
- در خروج از تمام دستگاه‌ها، مقدار `token_version` کاربر افزایش پیدا می‌کند. در نتیجه Access و Refresh Tokenهای قبلی در تمام دستگاه‌ها نامعتبر می‌شوند. Refresh Token معتبر دستگاه فعلی نیز Blacklist و Cookie مرورگر حذف می‌شود.
- نبودن Refresh Token، نامعتبر بودن آن یا تعلق آن به کاربر دیگر نباید مانع باطل‌سازی Access Token شود. همچنین Refresh Token کاربر دیگر نباید توسط این عملیات Blacklist شود.


## ۳. Orders و Checkout

| Method | Endpoint | کاربرد | دسترسی |
|---|---|---|---|
| POST | `/orders/checkout/` | اعتبارسنجی Cart و ساخت Order/Payment اولیه | Customer |
| GET | `/orders/` | تاریخچه سفارش مشتری | Customer |
| GET | `/orders/{order_id}/` | جزئیات سفارش خود | Customer/Staff مجاز |
| GET | `/orders/{order_id}/invoice/` | دریافت فاکتور | Customer مالک/Staff مجاز |
| POST | `/orders/{order_id}/cancellation-requests/` | درخواست لغو | Customer مالک |

در Body مربوط به Checkout، `food_id`, تعداد و شناسه/تعداد FoodAddOnها ارسال می‌شود؛ مبلغ نهایی ارسالی از Frontend مرجع نیست.

نمونه ساختار ورودی (بدون مبلغ):

```json
{
  "items": [
    {"food_id": "<food-uuid>", "quantity": 2, "addons": [
      {"food_addon_id": "<food-addon-uuid>", "quantity": 1}
    ]}
  ],
  "customer_note": "<optional note>"
}
```

## ۴. Payments

| Method | Endpoint | کاربرد | دسترسی |
|---|---|---|---|
| POST | `/payments/{payment_id}/initiate/` | شروع/ادامه پرداخت | Customer مالک یا Application Workflow |
| POST | `/payments/webhooks/{provider}/` | دریافت Callback/Webhook | Provider با Verify/Signature |
| GET | `/payments/{payment_id}/status/` | مشاهده وضعیت پرداخت | Customer مالک/Staff مجاز |

Endpoint وب‌هوک باید مستقل از Session مشتری و با اعتبارسنجی Provider محافظت شود. جزئیات امضا، IP allowlist یا Verify server-to-server وابسته به Provider است.

## ۵. Kitchen

| Method | Endpoint | کاربرد | دسترسی |
|---|---|---|---|
| GET | `/staff/kitchen/orders/` | صف سفارش‌های پرداخت‌شده | Kitchen Staff |
| GET | `/staff/kitchen/orders/{order_id}/` | جزئیات سفارش | Kitchen Staff |
| PATCH | `/staff/kitchen/order-items/{item_id}/status/` | تغییر وضعیت یک آیتم | Kitchen Staff مجاز |

Backend باید شرط پرداخت موفق را enforce کند؛ فیلتر UI کافی نیست.

## ۶. Management

منابع CRUD پیشنهادی:
- `/staff/categories/`
- `/staff/foods/`
- `/staff/addons/`
- `/staff/food-addons/`
- `/staff/tables/`
- `/staff/orders/`
- `/staff/cancellation-requests/`
- `/staff/restaurant-settings/`

سطح دسترسی هر منبع باید Role/Permission را بررسی کند.

## ۷. قرارداد مبلغ و Gateway

**واحد API:** تومان. تمام فیلدهای مبلغ در Response به‌صورت رشته عددی برگردانده می‌شوند و با `currency: "TOMAN"` مشخص می‌شوند.

نمونه Response برای Checkout:

```json
{
  "order": {
    "id": "<order-uuid>",
    "status": "PENDING_PAYMENT",
    "subtotal": "250000",
    "total": "275000",
    "currency": "TOMAN"
  },
  "payment": {
    "id": "<payment-uuid>",
    "status": "PENDING",
    "amount": "275000",
    "currency": "TOMAN"
  }
}
```

- مبلغ باید در OpenAPI از نوع `string` با Pattern `^[0-9]+$` مستند شود؛ مقدار JSON عددی یا Float نیست.
- درخواست Checkout فقط شناسه‌ها و تعدادها را می‌گیرد؛ هیچ مبلغی از Frontend مرجع نیست.
- برای `POST /payments/{payment_id}/initiate/` از Header با نام `Idempotency-Key` استفاده می‌شود. تکرار همان Key همان Attempt را بازمی‌گرداند؛ Retry جدید پس از شکست قطعی Key جدید دارد.
- `PaymentAttempt.provider_amount` و `provider_amount_unit` مبلغ و واحد ارسال‌شده به Provider را ثبت می‌کنند.
- اگر Provider ریال بخواهد، Adapter مقدار تومان را در ۱۰ ضرب می‌کند؛ اگر تومان بخواهد، بدون تغییر ارسال می‌کند. انتخاب واقعی و قرارداد دقیق Provider بعداً از مستند رسمی آن تعیین می‌شود.
- Callback فقط محرک Verify است؛ Backend باید امضا/اعتبار درخواست و مبلغ/واحد/Reference را طبق قرارداد Provider بررسی کند. Return URL مرورگر به‌تنهایی اثبات پرداخت نیست.
- Timeout یا نتیجه مبهم `UNKNOWN` است و پیش از Attempt جدید باید Reconciliation انجام شود.

جزئیات کامل در `../05-modeling/money-and-gateway-design.fa.md` و ADR-0006 آمده است.

## ۸. ملاحظات قراردادی


- API باید خطاهای اعتبارسنجی را با ساختار یکنواخت برگرداند.
- همه Endpointهای فهرست باید Pagination داشته باشند.
- Endpointهای تغییردهنده وضعیت باید مجوز، وضعیت قبلی و انتقال مجاز را بررسی کنند.
- Checkout و Callback پرداخت باید برای تکرار درخواست ایمن باشند (Idempotency).
- API Schema باید در کنار کد نسخه‌بندی و به‌روز شود.
- نام Endpointها و روش HTTP در این سند Outline هستند، نه قرارداد نهایی.
