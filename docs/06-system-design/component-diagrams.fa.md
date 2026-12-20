# نمودار مؤلفه‌های سیستم — Runtime فعلی

## نمای مؤلفه‌ها

```mermaid
flowchart LR
    Customer[مرورگر مشتری] --> FE[React + Vite]
    Staff[مرورگر Kitchen / Service] --> FE
    FE -->|REST / JSON| NGINX[Nginx]
    NGINX -->|/api/| API[Django REST Framework]
    NGINX -->|/admin/| ADMIN[Django Admin]
    API --> DB[(PostgreSQL)]
    API --> REDIS[(Redis)]
    API --> SMS[کاوه‌نگار یا Console SMS]
    API --> ZP[ZarinPal REST API v4]
```

Django Appهای فعلی عبارت‌اند از `identity`، `customer_auth`، `catalog`، `tables`، `restaurant_settings`، `orders` و `payments`. نقش عملیاتی در `identity.User.staff_role` ذخیره می‌شود: API آشپزخانه از `IsKitchenStaff` با نقش‌های `KITCHEN`/`MANAGER` و API تحویل از `IsServiceStaff` با نقش‌های `SERVICE`/`MANAGER` استفاده می‌کنند. `is_staff` فقط دسترسی Django Admin را کنترل می‌کند. SMS یک Service در Customer Auth است و App مستقل Staff Access یا Notifications وجود ندارد.

## توالی احراز هویت مشتری

```mermaid
sequenceDiagram
    participant C as Customer
    participant FE as React
    participant API as Django API
    participant R as Redis
    participant DB as PostgreSQL
    participant SMS as SMS Provider
    C->>FE: ورود شماره موبایل
    FE->>API: GET csrf/
    API-->>FE: CSRF Cookie و Token
    FE->>API: POST otp/request
    API->>R: بررسی اتمیک محدودیت و ذخیره Digest کد
    API->>SMS: ارسال OTP
    FE->>API: POST otp/verify همراه CSRF
    API->>R: Verify و مصرف اتمیک OTP
    API->>DB: ایجاد/بازیابی User تأییدشده
    API-->>FE: Access JWT و HttpOnly Refresh Cookie
```

## توالی Checkout و پرداخت

```mermaid
sequenceDiagram
    participant C as Customer
    participant FE as React
    participant O as Orders
    participant DB as PostgreSQL
    participant P as Payments
    participant Z as ZarinPal
    participant K as Kitchen
    C->>FE: تأیید سبد
    FE->>O: POST checkout + Bearer + Table Session + Idempotency Key
    O->>DB: اعتبارسنجی و ایجاد اتمیک Order/Items/Payment
    O-->>FE: Order و Payment
    FE->>P: POST payment request
    P->>Z: درخواست پرداخت
    Z-->>FE: Redirect URL
    Z-->>P: Callback مرورگر (Authority, Status)
    P->>Z: Verify سمت سرور
    P->>DB: ثبت Payment موفق و Order در صف
    K->>DB: دریافت سفارش‌های پرداخت‌شده و واجد شرایط
```

## مرزهای امنیتی

- Access JWT فقط در حافظه React است؛ Refresh Token در HttpOnly Cookie قرار می‌گیرد.
- POSTهای احراز هویت از CSRF محافظت می‌شوند.
- OTP و شمارنده Rate Limit در Redis قرار دارند؛ Fallback ناامن وجود ندارد.
- Checkout قیمت معتبر را دوباره محاسبه و TableSession متصل را بررسی می‌کند.
- Query آشپزخانه هم موفق‌بودن Payment و هم نقش عملیاتی را سمت سرور enforce می‌کند؛ ثبت تحویل فقط برای `SERVICE`/`MANAGER` مجاز است.
- `OrderActivity` تغییر وضعیت‌های عملیاتی و تحویل را همراه User ثبت‌کننده نگهداری می‌کند.
- Redirect مرورگر جایگزین Verify Provider نیست.

نمودار لغو/Refund در نمای Runtime فعلی نیامده است؛ چون این گردش‌کارها پیاده‌سازی نشده‌اند.
