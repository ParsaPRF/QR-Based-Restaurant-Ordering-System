# راهنمای احراز هویت، نقش‌ها و استفاده از API

**نسخه مرجع:** `main` / `5876477` / ۲۲ دسامبر ۲۰۲۶

این سند جریان واقعی ورود و Headerهای مورد نیاز API را توضیح می‌دهد. نام فیلدها و مسیرها از کد فعلی Backend استخراج شده‌اند. برای جزئیات کامل همه Routeها به `backend/VALID_URLS.md` و برای Schema تولیدشده به Swagger مراجعه کنید.

## ۱. مدل هویت و نقش‌ها

سامانه از مدل کاربر سفارشی `identity.User` استفاده می‌کند. شناسه ورود شماره موبایل است و `username` در مدل حذف شده است.

| نقش عملیاتی | کاربر | مسیر اصلی UI | قابلیت اصلی |
|---|---|---|---|
| `CUSTOMER` | مشتری | `/` و صفحات سفارش | مشاهده منو، ایجاد نشست میز، ورود OTP، ثبت سفارش و مشاهده سفارش‌های خود |
| `KITCHEN` | آشپزخانه | `/staff/orders` | مشاهده سفارش‌های پرداخت‌شده و تغییر وضعیت آماده‌سازی آیتم‌ها |
| `SERVICE` | سرویس | `/staff/service` | مشاهده سفارش‌های READY و ثبت تحویل |
| `MANAGER` | مدیر | `/management` | مدیریت کاتالوگ، AddOn، کارکنان، میزها/QR و تنظیمات |

سه مفهوم باید جدا بمانند:

- `staff_role`: نقش عملیاتی محصول و مبنای Permissionهای API.
- `is_staff`: اجازه ورود به Django Admin.
- `is_superuser`: اختیار مدیریتی کامل Django Admin.

`MANAGER` با API مدیریت کارکنان ساخته نمی‌شود؛ آن API فقط حساب‌های `KITCHEN` و `SERVICE` را Provision می‌کند. حساب Manager باید از مسیر مورداعتماد از قبل ایجاد و نقش آن تنظیم شود.

## ۲. جریان ورود با OTP

### مرحله اول: دریافت CSRF Token

```http
GET /api/v1/customer-auth/csrf/
```

پاسخ نمونه:

```json
{
  "csrfToken": "<csrf-token>"
}
```

در همین پاسخ Cookie مربوط به CSRF نیز تنظیم می‌شود. در درخواست‌های POST محافظت‌شده، مقدار دریافتی را در Header با نام `X-CSRFToken` بفرستید و Cookieها را نیز نگه دارید.

### مرحله دوم: درخواست OTP

```http
POST /api/v1/customer-auth/otp/request/
Content-Type: application/json
X-CSRFToken: <csrf-token>
```

بدنه نمونه:

```json
{
  "phone_number": "+98XXXXXXXXXX"
}
```

موارد مهم:

- شماره با Validator مدل User اعتبارسنجی می‌شود.
- OTP شش‌رقمی است و در Redis با زمان عمر ۱۲۰ ثانیه ذخیره می‌شود.
- سقف تلاش تأیید OTP برابر پنج بار است.
- محدودیت درخواست نمونه: پنج درخواست برای هر شماره و پنجاه درخواست برای هر IP در پنجره پانزده‌دقیقه‌ای؛ Cooldown درخواست مجدد شصت ثانیه است.
- در صورت Rate Limit، پاسخ `429` و Header `Retry-After` برمی‌گردد.
- در صورت در دسترس نبودن Redis یا خطای تنظیمات/ارسال SMS، پاسخ `503` صادر می‌شود؛ سیستم در این وضعیت OTP را بدون کنترل Rate Limit قبول نمی‌کند.
- در Demo با `SMS_PROVIDER=console` پیامک واقعی ارسال نمی‌شود و OTP در لاگ Backend دیده می‌شود.

پاسخ موفق نمونه:

```json
{
  "detail": "OTP request accepted."
}
```

### مرحله سوم: تأیید OTP

```http
POST /api/v1/customer-auth/otp/verify/
Content-Type: application/json
X-CSRFToken: <csrf-token>
```

بدنه نمونه:

```json
{
  "phone_number": "+98XXXXXXXXXX",
  "otp": "123456"
}
```

پاسخ موفق شامل Access Token است:

```json
{
  "detail": "Phone number verified successfully.",
  "access": "<access-jwt>",
  "token_type": "Bearer"
}
```

در همان پاسخ، Backend کوکی `refresh_token` را تنظیم می‌کند. Refresh Token در Body برگردانده نمی‌شود.

### مرحله چهارم: استفاده از Access Token

برای APIهای محافظت‌شده:

```http
Authorization: Bearer <access-jwt>
```

Access Token فعلی ده دقیقه عمر دارد. در Frontend، Access Token در حافظه ماژول `authService.js` نگهداری می‌شود، نه در Local Storage.

### مرحله پنجم: تمدید نشست

```http
POST /api/v1/customer-auth/token/refresh/
X-CSRFToken: <csrf-token>
Cookie: refresh_token=<http-only-cookie>
```

Backend Refresh Cookie را می‌خواند، Token Version را بررسی و در صورت اعتبار، Access Token جدید صادر می‌کند. با فعال بودن Rotation، Refresh Cookie جدید نیز تنظیم می‌شود. عمر Refresh Token در تنظیمات فعلی هفت روز است.

ویژگی‌های Cookie در کد:

- نام: `refresh_token`
- مسیر: `/api/v1/customer-auth/`
- `HttpOnly=True`
- `SameSite=Lax`
- `Secure=not DEBUG`؛ بنابراین در Docker Demo با Debug روشن، Cookie امن Secure نیست و این تنظیم برای انتشار Production کافی نیست.

### مرحله ششم: خروج

- `POST /api/v1/customer-auth/logout/`: ابطال Access Token و Refresh Token نشست فعلی و حذف Cookie.
- `POST /api/v1/customer-auth/logout/all/`: افزایش `token_version` و بی‌اعتبارکردن نشست‌های قبلی کاربر در همه دستگاه‌ها.

هر دو درخواست به Bearer Access Token و CSRF نیاز دارند.

## ۳. ورود کارکنان و مدیر

ورود کارکنان و مدیر از همان OTP مشترک استفاده می‌کند؛ تفاوت، نقش از پیش ثبت‌شده حساب است.

1. کارمند از `/staff/login` و مدیر از `/management/login` وارد می‌شود.
2. Frontend درخواست OTP و سپس تأیید OTP را اجرا می‌کند.
3. پس از تأیید، Frontend درخواست زیر را می‌فرستد:

```http
GET /api/v1/customer-auth/staff/me/
Authorization: Bearer <access-jwt>
```

4. پاسخ نمونه:

```json
{
  "staff_role": "KITCHEN",
  "first_name": "نام",
  "last_name": "نام خانوادگی"
}
```

5. `StaffLayout` نقش `KITCHEN` و `SERVICE` را برای رابط عملیاتی جدا می‌کند. `ManagementLayout` فقط `MANAGER` را قبول می‌کند.
6. درخواست‌های مدیریت علاوه بر Guard فرانت‌اند، در Backend با `IsManager` محافظت می‌شوند.

اگر حساب `CUSTOMER` به مسیر `staff/me/` مراجعه کند، پاسخ `403` می‌گیرد. حساب مدیر نباید از طریق فرم مدیریت کارکنان ایجاد شود.

## ۴. ورود به Checkout و مفهوم نشست میز

نشست میز و هویت مشتری دو مفهوم مستقل‌اند:

- `TableSession` مشخص می‌کند درخواست از کدام میز و نشست معتبر می‌آید.
- Access JWT مشخص می‌کند کدام مشتری احراز هویت شده است.

ابتدا میز با QR یا ورود دستی شناسایی می‌شود:

```http
POST /api/v1/tables/qr/resolve/
Content-Type: application/json
```

```json
{
  "token": "<raw-qr-token>"
}
```

یا:

```http
POST /api/v1/tables/manual/verify/
Content-Type: application/json
```

```json
{
  "table_number": "1",
  "access_code": "123456"
}
```

پاسخ ساخت نشست شامل `table_session_token` است. Frontend این مقدار را در `sessionStorage` نگهداری می‌کند و در درخواست‌های بعدی با هدر `X-Table-Session` می‌فرستد.

پس از ورود مشتری، Frontend نشست میز را به مشتری متصل می‌کند:

```http
POST /api/v1/tables/sessions/current/attach-customer/
Authorization: Bearer <access-jwt>
X-Table-Session: <table-session-token>
```

سپس Checkout:

```http
POST /api/v1/orders/checkout/
Authorization: Bearer <access-jwt>
X-Table-Session: <table-session-token>
Idempotency-Key: <unique-key>
Content-Type: application/json
```

نمونه Body:

```json
{
  "items": [
    {
      "menu_item_id": 1,
      "quantity": 2,
      "addons": [
        {
          "addon_id": 3,
          "quantity": 1
        }
      ]
    }
  ],
  "customer_note": "توضیح اختیاری"
}
```

`Idempotency-Key` باید برای هر اقدام جدید Checkout یکتا باشد و هنگام Retry همان درخواست بدون تغییر Payload حفظ شود. استفاده مجدد از همان کلید با Payload متفاوت رد می‌شود.

Backend قیمت غذا، قیمت افزودنی، موجودی، وضعیت پذیرش سفارش و اعتبار نشست را بررسی می‌کند. Frontend مرجع نهایی قیمت نیست.

## ۵. جریان پرداخت و تحویل

1. Checkout یک Order و Payment ایجاد می‌کند.
2. مشتری درخواست پرداخت را به `/api/v1/payments/{payment_id}/request/` می‌فرستد.
3. Backend PaymentAttempt را می‌سازد و Payment URL زرین‌پال را برمی‌گرداند.
4. پس از بازگشت از درگاه، Callback سمت Backend Verify را انجام می‌دهد.
5. فقط Verify موفق، سفارش را وارد وضعیت `QUEUED` می‌کند.
6. Kitchen وضعیت آیتم‌ها را از `QUEUED` به `IN_PREPARATION` و سپس `READY` می‌برد.
7. وقتی تمام آیتم‌ها READY باشند، Service می‌تواند تحویل سفارش را ثبت کند؛ رویداد و زمان تحویل ذخیره می‌شود.

Redirect مرورگر به صفحه موفقیت جایگزین Verify سمت Backend نیست. وضعیت پرداخت نامشخص (`UNKNOWN`) نیازمند تطبیق است و نباید بدون بررسی دوباره تلاش پرداخت شود.

## ۶. استفاده از Swagger

در محیط Debug:

- Swagger UI: `/api/docs/`
- ReDoc: `/api/redoc/`
- OpenAPI Schema: `/api/schema/`

در اجرای مستقیم نمونه:

```text
http://127.0.0.1:8000/api/docs/
```

در Docker با پورت 8082:

```text
http://localhost:8082/api/docs/
```

راهنمای استفاده:

1. API موردنظر را بر اساس Tag پیدا کنید.
2. Schema ورودی، پارامتر Path/Query/Header و پاسخ‌ها را بررسی کنید.
3. برای عملیات نیازمند Access Token از سازوکار Authorize در Swagger استفاده کنید، اگر Security Scheme آن Operation در Schema اعمال شده باشد.
4. برای عملیات CSRF-protected علاوه بر Bearer Token، Cookie و Header مربوط نیز لازم است؛ Swagger به‌تنهایی تضمین نمی‌کند جریان Cookie/CSRF در مرورگر به شکل کامل انجام شده باشد.
5. برای مسیرهای دارای `X-Table-Session` و `Idempotency-Key` این Headerها را جداگانه مقداردهی کنید.

Swagger و ReDoc فقط در حالت Debug به URL configuration اضافه می‌شوند. آن‌ها را به‌عنوان URLهای عمومی Production معرفی نکنید.

## ۷. خطاهای رایج

| HTTP | معنی متداول در این پروژه | بررسی پیشنهادی |
|---|---|---|
| `400` | ورودی نامعتبر، OTP اشتباه/منقضی یا Header نامعتبر | Schema و پیام `detail` را بررسی کنید. |
| `401` | Access Token نامعتبر/منقضی یا نشست میز نامعتبر | Refresh را اجرا یا نشست میز را دوباره ایجاد کنید. |
| `403` | نقش مجاز نیست یا CSRF ناموفق است | `staff_role` و Header/Cookie CSRF را بررسی کنید. |
| `409` | تعارض وضعیت دامنه، مانند رستوران بسته یا کلید Idempotency ناسازگار | وضعیت سفارش، تنظیمات رستوران و Payload قبلی را بررسی کنید. |
| `429` | Rate Limit یا تلاش OTP بیش از حد | `Retry-After` را رعایت کنید. |
| `502` / `503` | خطای ارتباط با درگاه یا سرویس وابسته | Log Backend و وضعیت سرویس Provider را بررسی کنید؛ نتیجه UNKNOWN را بدون تطبیق Retry نکنید. |

## ۸. نکات امنیتی برای ارائه API

- OTP خام در Redis ذخیره نمی‌شود؛ Digest آن ذخیره می‌شود.
- توکن QR و کد دسترسی میز به‌صورت Hash/Digest ذخیره می‌شوند.
- Access Token با `token_version` و فهرست Access Tokenهای Revoked اعتبارسنجی می‌شود.
- Refresh Token در Cookie از نوع HttpOnly نگهداری می‌شود.
- کنترل مالکیت Payment و Order در Backend انجام می‌شود.
- برای Checkout قیمت از دیتابیس Backend محاسبه می‌شود.
- تنظیمات Debug/HTTP نمونه Demo را نباید مستقیماً به اینترنت عمومی منتقل کرد.
