# گردش‌کارهای سیستم (System Workflows)

<!-- BEGIN: table-qr-admin-workflow-fa -->
## ۰. تولید و چرخش کد QR در Django Admin

مدیر مجاز وارد فهرست Restaurant Tables می‌شود، دقیقاً یک میز را انتخاب می‌کند و Action با عنوان `Rotate QR token for one selected table` را اجرا می‌کند. پنل مدیریت توکن تصادفی جدید می‌سازد، نشانی مشتری را با الگوی `FRONTEND_BASE_URL/q/<token>` تشکیل می‌دهد و تصویر PNG کد QR را نمایش می‌دهد. در صفحه نتیجه، شماره میز، نشانی مشتری و لینک `Download QR Code (PNG)` قرار دارد.

فقط Digest توکن در دیتابیس نگهداری می‌شود. مقدار خام توکن در URL و تصویر QR وجود دارد و از دیتابیس قابل بازیابی نیست. اجرای دوباره Action توکن را Rotate کرده و QR قبلی را بلافاصله نامعتبر می‌کند؛ بنابراین باید نسخه جدید چاپ و جایگزین QR نصب‌شده شود.

نشانی Frontend باید از دستگاه مشتری قابل دسترسی باشد. آدرسی که شامل `localhost` است فقط زمانی مناسب است که مرورگر روی همان دستگاه اجرای برنامه باشد. برای اسکن با گوشی، پیش از تولید QR مقدار مناسب LAN یا آدرس عمومی برنامه را تنظیم کنید و از قابل‌دسترسی‌بودن Frontend روی آن آدرس مطمئن شوید.
<!-- END: table-qr-admin-workflow-fa -->

## ۱. شناسایی میز و ایجاد نشست (Session)

مشتری می‌تواند بدون شناسایی میز، منوی عمومی رستوران را مشاهده کند. اما برای ثبت سفارش، وجود یک نشست معتبر میز الزامی است. مشتری می‌تواند از دو روش، میز خود را مشخص کند: اسکن QR میز یا واردکردن دستی شماره میز و کد دسترسی آن.

### ۱.۱. شناسایی میز از طریق QR

```mermaid
sequenceDiagram
    actor Customer
    participant Browser
    participant API
    participant Tables

    Customer->>Browser: Scan table QR
    Browser->>API: Submit QR token
    API->>Tables: Resolve QR token digest
    Tables-->>API: Verify active table
    API->>Tables: Create anonymous TableSession
    Tables-->>API: Session token
    API-->>Browser: Table context + session token
    Browser-->>Customer: Confirm table context
```

توکن QR با Digest ذخیره‌شده در دیتابیس بررسی می‌شود. اگر توکن نامعتبر باشد، API درخواست را رد می‌کند. اگر میز غیرفعال باشد، نشست جدید ایجاد نمی‌شود. مشاهده منوی عمومی مستقل از شناسایی میز باقی می‌ماند.

### ۱.۲. شناسایی دستی میز

```mermaid
sequenceDiagram
    actor Customer
    participant Browser
    participant API
    participant Tables
    participant Redis

    Customer->>Browser: Enter table number and access code
    Browser->>API: Submit table number + access code
    API->>Redis: Atomically check and consume all three limits
    Redis-->>API: Allow or reject + Retry-After
    API->>Tables: Verify table and access code
    Tables-->>API: Verification result
    API->>Tables: Create anonymous TableSession
    Tables-->>API: Session token
    API-->>Browser: Table context + session token
    Browser-->>Customer: Confirm table context
```

تأیید دستی میز با Redis محدودسازی نرخ (Rate Limiting) می‌شود. محدودکننده، سهمیه را به‌صورت اتمیک در سه محدوده بررسی و مصرف می‌کند:

- ترکیب میز و IP: پنج درخواست در هر بازه ۱۵ دقیقه‌ای.
- هر میز، مستقل از IP: پنجاه درخواست در هر بازه ۱۵ دقیقه‌ای.
- هر IP، مستقل از میز: پنجاه درخواست در هر بازه ۱۵ دقیقه‌ای.

هر درخواست مجازشده، چه اطلاعات ورودی معتبر باشند و چه نامعتبر، سهمیه مصرف می‌کند. درخواست مسدودشده هیچ شمارنده‌ای را افزایش نمی‌دهد.

بررسی محدودیت‌ها و به‌روزرسانی شمارنده‌ها در یک Redis Lua Script واحد و به‌صورت اتمیک انجام می‌شود. اگر چند محدودیت نقض شوند، `Retry-After` بر اساس بیشترین TTL باقی‌مانده محاسبه می‌شود. در صورت قطع Redis، درخواست با HTTP 503 رد می‌شود و عبور از محدودیت‌ها HTTP 429 برمی‌گرداند.

### ۱.۳. چرخه عمر نشست میز

مرورگر برای درخواست‌هایی که به نشست فعال میز نیاز دارند، توکن نشست را در هدر `X-Table-Session` ارسال می‌کند.

ویژگی‌های نشست میز:

- پس از شناسایی موفق میز، به‌صورت ناشناس ایجاد می‌شود.
- مدت اعتبار محدودی دارد.
- پس از احراز هویت موفق با OTP، می‌تواند به مشتری احراز هویت‌شده متصل شود.
- امکان انقضا یا ابطال آن وجود دارد.
- به‌تنهایی هویت مشتری یا مجوز ثبت سفارش ایجاد نمی‌کند.

پس از تأیید موفق OTP، مشتری احراز هویت‌شده به نشست فعال میز متصل می‌شود. غیرفعال‌کردن میز، نشست‌های فعال آن را باطل می‌کند؛ اما سفارش‌های تاریخی حفظ می‌شوند.

## ۲. درخواست و تأیید OTP

این Workflow از دو مرحله اصلی تشکیل شده است: درخواست کد و تأیید کد.

### ۲.۱. درخواست کد OTP

```mermaid
sequenceDiagram
    autonumber
    actor Customer
    participant UI as React
    participant API as Django API
    participant CA as Customer Auth
    participant Redis
    participant Notify as Notifications
    participant SMS as SMS Gateway

    Customer->>UI: Enter phone number
    UI->>API: Request OTP
    API->>CA: request_otp(phone, trusted_client_ip)

    CA->>CA: Validate and normalize phone to E.164
    CA->>CA: Derive HMAC identifiers for phone and IP
    CA->>Redis: Execute atomic rate-limit Lua Script

    Note over CA,Redis: Phone: 5 / 15m<br/>IP: 50 / 15m<br/>Cooldown: 60s

    alt Active phone cooldown
        Redis-->>CA: COOLDOWN + retry_after
        CA-->>API: Rate limit rejection
        API-->>UI: HTTP 429 + Retry-After
    else Phone or IP limit exceeded
        Redis-->>CA: RATE_LIMITED + retry_after
        CA-->>API: Rate limit rejection
        API-->>UI: HTTP 429 + Retry-After
    else Request allowed
        Redis-->>CA: ALLOWED (counters updated; cooldown created)

        CA->>CA: Generate 6-digit OTP using CSPRNG
        CA->>CA: Calculate HMAC-SHA256 digest
        CA->>Redis: Store challenge digest and state

        Note over CA,Redis: Challenge TTL = 120 seconds

        CA->>Notify: Request SMS delivery
        Notify->>SMS: Submit OTP message
        SMS-->>Notify: Provider submission result
        Notify-->>CA: Delivery submission result

        CA-->>API: OTP request result
        API-->>UI: Request response
    end

    Note over CA,Redis: Any Redis failure must stop the workflow with HTTP 503. No PostgreSQL fallback is allowed.
```

### سیاست اجرایی Rate Limiting

- محدودیت درخواست برای هر شماره تلفن برابر با ۵ درخواست در هر پنجره ۱۵ دقیقه‌ای است.
- محدودیت درخواست برای هر IP برابر با ۵۰ درخواست در هر پنجره ۱۵ دقیقه‌ای است.
- فاصله اجباری بین درخواست‌های متوالی برای یک شماره تلفن ۶۰ ثانیه است.
- پنجره‌های زمانی بر اساس زمان سرور Redis محاسبه می‌شوند.
- شماره تلفن پیش از تولید شناسه HMAC باید به قالب استاندارد E.164 تبدیل شود.
- IP درخواست‌کننده باید از اطلاعات معتبر سمت سرور استخراج شود. هدرهایی مانند `X-Forwarded-For` فقط در صورت استفاده از Reverse Proxy مورد اعتماد و پیکربندی صحیح آن مجاز هستند.
- برای تولید شناسه‌های HMAC شماره تلفن و IP از Secret اختصاصی استفاده می‌شود. این Secret باید مستقل از Secret مربوط به Digest کد OTP باشد.
- بررسی Cooldown، افزایش شمارنده‌های Phone و IP، بررسی سقف مجاز و ایجاد Cooldown باید در یک Redis Lua Script به‌صورت اتمیک اجرا شوند.
- درخواست‌هایی که در مرحله Cooldown رد می‌شوند، شمارنده‌های ۱۵ دقیقه‌ای را افزایش نمی‌دهند.
- درخواست‌هایی که از مرحله Cooldown عبور می‌کنند، در هر دو شمارنده ثبت می‌شوند؛ حتی اگر یکی از محدودیت‌ها نقض شده باشد.
- Cooldown فقط برای درخواست‌هایی ثبت می‌شود که هر دو محدودیت Phone و IP را رعایت کرده باشند.
- در صورت عبور از محدودیت، API باید پاسخ HTTP 429 همراه با هدر `Retry-After` برگرداند. این مقدار بر اساس زمان باقی‌مانده تا رفع محدودیت محاسبه می‌شود.
- اگر هر دو محدودیت Phone و IP هم‌زمان نقض شده باشند، زمان انتظار باید بر اساس بیشترین زمان باقی‌مانده میان محدودیت‌های نقض‌شده محاسبه شود.
- درخواست‌هایی که از Rate Limiter مجوز گرفته‌اند، سهمیه خود را مصرف می‌کنند؛ حتی اگر ارسال SMS در مرحله بعدی ناموفق باشد.
- در صورت عدم دسترسی به Redis، API باید خطای کنترل‌شده HTTP 503 برگرداند و از PostgreSQL به‌عنوان جایگزین استفاده نکند.

### ۲.۲. تأیید کد OTP

```mermaid
sequenceDiagram
    autonumber
    actor Customer
    participant UI as React
    participant API as Django API
    participant CA as Customer Auth
    participant Redis
    participant Identity
    participant DB as PostgreSQL

    Customer->>UI: Enter received OTP
    UI->>API: Submit OTP for verification
    API->>CA: verify_otp(phone, code)

    CA->>Redis: Retrieve challenge state
    CA->>Redis: Verify and consume challenge atomically

    alt Invalid OTP and attempts remain
        Redis-->>CA: Reject and increment failed attempts
        CA-->>API: Verification failure
        API-->>UI: Invalid code response
    else Expired or attempts exceeded
        Redis-->>CA: Challenge expired or blocked
        CA-->>API: Verification failure
        API-->>UI: Expired or blocked response
    else Valid OTP
        Redis-->>CA: Challenge verified and consumed
        CA->>Identity: Get or create User
        Identity->>DB: Retrieve or create User
        Identity->>DB: Update phone_verified_at
        DB-->>Identity: Persisted User
        Identity-->>CA: Verified User
        CA-->>API: Verification successful
        API-->>UI: Authentication success response
    end
```

### سیاست‌های قطعی OTP در MVP

| مشخصه | مقدار |
|---|---|
| طول کد | ۶ رقم |
| مدت اعتبار Challenge | ۱۲۰ ثانیه |
| فاصله مجاز ارسال مجدد | ۶۰ ثانیه |
| حداکثر تلاش ناموفق برای هر Challenge | ۵ بار |
| روش ارسال | SMS |
| قابلیت استفاده مجدد | ندارد؛ هر کد فقط یک بار قابل استفاده است |

### قواعد اجرایی و امنیتی

- تولید OTP باید با استفاده از مولد امن اعداد تصادفی (CSPRNG) انجام شود.
- مقدار خام OTP در Redis ذخیره نمی‌شود؛ Digest مبتنی بر HMAC-SHA256 نگهداری می‌شود.
- کلید محرمانه HMAC باید مستقل از Redis و خارج از Git نگهداری شود.
- شناسه مورد استفاده در کلیدهای Redis باید از شماره تلفن مشتق‌شده با HMAC باشد؛ شماره تلفن خام نباید در نام کلید Redis قرار بگیرد.
- Rate Limiting بر اساس شماره تلفن و IP اعمال می‌شود.
- کنترل تعداد تلاش‌ها و مصرف یک‌باره Challenge باید به‌صورت اتمیک انجام شود تا درخواست‌های هم‌زمان نتوانند یک کد را چند بار مصرف کنند.
- Notifications فقط مسئول ارسال پیام و ثبت نتیجه Provider است و نباید منطق اعتبارسنجی OTP را اجرا کند.
- مقدار خام OTP نباید در Logها یا سوابق عمومی ارسال پیام ذخیره شود.
- اطلاعات موقت Challenge در Redis نگهداری می‌شوند و برای آن‌ها مدل ORM در PostgreSQL تعریف نمی‌شود.
- پس از تأیید موفق، Customer Auth از Identity برای ایجاد یا بازیابی User استفاده می‌کند.
- زمان تأیید شماره تلفن در فیلد `phone_verified_at` و در PostgreSQL ثبت می‌شود.
- اگر Redis در دسترس نباشد، فرآیند OTP باید با خطای کنترل‌شده متوقف شود؛ استفاده از PostgreSQL به‌عنوان جایگزین مجاز نیست.
- تصمیم نهایی درباره نوع Token، نحوه صدور، نگهداری و ابطال آن هنوز باز است و باید در تصمیم معماری جداگانه مشخص شود.

## ۳. Checkout و پرداخت

```mermaid
sequenceDiagram
    actor Customer
    participant UI
    participant Checkout as Checkout Workflow
    participant Settings
    participant Catalog
    participant Orders
    participant Payments
    participant Gateway

    Customer->>UI: Confirm cart
    UI->>Checkout: Submit items + table context
    Checkout->>Settings: Check hours and orders_enabled
    Checkout->>Catalog: Revalidate food/add-on availability and prices
    Checkout->>Checkout: Recalculate total on server
    Checkout->>Orders: Create independent pending Order with snapshots
    Checkout->>Payments: Create Payment and PaymentAttempt
    Payments->>Gateway: Initiate payment
    Gateway-->>UI: Redirect/Payment URL (provider flow)
    Gateway-->>Payments: Callback/Webhook
    Payments->>Gateway: Verify transaction
    Payments->>Payments: Apply result once (idempotent)
    Payments->>Orders: Payment SUCCESS; move Order to QUEUED
```

**قانون قطعی:** تا زمانی که نتیجه پرداخت به‌صورت معتبر در Backend تأیید و ثبت نشده باشد، سفارش نباید در Kitchen Queue ظاهر شود.

## ۴. آماده‌سازی و نمایش به مشتری

```mermaid
sequenceDiagram
    actor KitchenStaff
    participant KitchenUI
    participant API
    participant Orders
    actor Customer
    participant CustomerUI

    KitchenStaff->>KitchenUI: Open kitchen queue
    KitchenUI->>API: GET paid kitchen orders
    API->>Orders: Query kitchen-eligible orders
    Orders-->>API: Paid orders and items
    API-->>KitchenUI: Queue
    KitchenStaff->>KitchenUI: Change one item status
    KitchenUI->>API: PATCH order-item status
    API->>Orders: Validate transition and persist history
    Orders-->>API: Updated item
    CustomerUI->>API: Poll order status
    API-->>CustomerUI: Current item statuses
    CustomerUI-->>Customer: Show updated status
```

`READY` یعنی آماده دریافت. `COMPLETED` یعنی تحویل واقعی؛ مسئول ثبت آن هنوز تعیین نشده است.

## ۵. لغو و Refund

```mermaid
sequenceDiagram
    actor Customer
    participant UI
    participant Orders
    actor Staff
    participant Payments
    participant Gateway

    Customer->>UI: Request cancellation
    UI->>Orders: Create CancellationRequest
    Orders-->>Staff: Pending request visible
    Staff->>Orders: Approve or reject

    alt Approved and payment exists
        Orders->>Payments: Start refund process
        Payments->>Gateway: Refund request
        Gateway-->>Payments: Refund result/reference
        Payments->>Payments: Update refund status
    else Rejected
        Orders->>Orders: Mark request rejected
    end
```

تأیید لغو و موفقیت Refund دو رویداد مستقل‌اند. وضعیت‌های `Pending`، `Accepted`، `Failed` و `Unknown` برای Refund باید بر اساس Gateway منتخب نهایی شوند.

## ۶. محدودیت پذیرش سفارش

در Checkout باید دو شرط با هم برقرار باشند:

۱. `orders_enabled = true`

۲. زمان جاری در Timezone رستوران داخل بازه کاری باشد.

در غیر این صورت سفارش جدید رد می‌شود، اما API عمومی منو و تاریخچه سفارش مشتری همچنان فعال است.
