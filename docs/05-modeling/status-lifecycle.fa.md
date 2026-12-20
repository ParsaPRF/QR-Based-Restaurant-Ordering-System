# چرخه عمر وضعیت‌ها — Runtime و طراحی آینده

این سند وضعیت‌های موجود در مدل‌های Django را از وضعیت‌های مفهومی و آینده جدا می‌کند.

## ۱. Order

مقادیر فعلی `Order.Status`:

```text
PENDING_PAYMENT
QUEUED
IN_PREPARATION
READY
COMPLETED
CANCELLATION_REQUESTED   # فقط مقدار Enum؛ جریان لغو وجود ندارد
CANCELLED                # فقط مقدار Enum؛ جریان لغو وجود ندارد
EXPIRED                  # فقط مقدار Enum؛ انقضای خودکار وجود ندارد
```

انتقال‌هایی که API فعلی اجرا می‌کند:

```mermaid
stateDiagram-v2
    [*] --> PENDING_PAYMENT
    PENDING_PAYMENT --> QUEUED: Verify موفق پرداخت زرین‌پال
    QUEUED --> IN_PREPARATION: شروع حداقل یک آیتم
    IN_PREPARATION --> READY: آماده‌شدن تمام آیتم‌ها
    QUEUED --> READY: همه آیتم‌ها از ابتدا READY هستند
    READY --> COMPLETED: تأیید تحویل واقعی توسط SERVICE یا MANAGER
```

موفقیت مالی در `Payment.status` ذخیره می‌شود، نه در وضعیت جداگانه `PAID` برای Order. Query آشپزخانه موفق‌بودن Payment را نیز بررسی می‌کند.

## ۲. OrderItem — پیاده‌سازی فعلی

وضعیت‌های موجود: `QUEUED`، `IN_PREPARATION` و `READY`.

```mermaid
stateDiagram-v2
    [*] --> QUEUED
    QUEUED --> IN_PREPARATION
    IN_PREPARATION --> READY
```

`COMPLETED` وضعیت سطح Order است، نه OrderItem. API فعلی انتقال دلخواه به عقب یا لغو یک آیتم را ارائه نمی‌کند.

## ۳. Payment و PaymentAttempt

`Payment.Status`: `PENDING`، `SUCCESS`، `FAILED`، `CANCELLED` و `UNKNOWN`.

`PaymentAttempt.Status`: `INITIATED`، `REDIRECTED`، `VERIFYING`، `SUCCESS`، `FAILED` و `UNKNOWN`.

Callback زرین‌پال Verify سمت سرور را آغاز می‌کند. `UNKNOWN` به معنی موفقیت نیست؛ API فعلی برای نتیجه نامعلوم حل‌نشده، Retry کور را مسدود می‌کند. رسیدگی به Callback برای Payment از قبل موفق‌شده Idempotent است.

## ۴. Cancellation و Refund — صرفاً طراحی

مدل‌های Django به نام `CancellationRequest` و `Refund` در نسخه فعلی وجود ندارند. چرخه مفهومی آینده به شکل زیر است:

```mermaid
stateDiagram-v2
    [*] --> PENDING
    PENDING --> APPROVED
    PENDING --> REJECTED
```

```mermaid
stateDiagram-v2
    [*] --> PENDING
    PENDING --> SUBMITTED
    SUBMITTED --> SUCCESS
    SUBMITTED --> FAILED
    SUBMITTED --> UNKNOWN
    UNKNOWN --> SUCCESS
    UNKNOWN --> FAILED
```

تا زمانی که مدل، مجوز، Idempotency، ارتباط Provider و تست پیاده‌سازی نشده‌اند، API لغو یا Refund را موجود معرفی نکن.

## ۵. انقضای پرداخت معلق

مقدار `Order.Status.EXPIRED` وجود دارد، اما Scheduler/Worker برای انقضای خودکار و آزادسازی منابع پیدا نشد. مدت انقضا و رفتار تطبیق تراکنش هنوز TBD هستند.

## ۶. نکته دسترسی

API تغییر وضعیت آیتم‌های آشپزخانه از `IsKitchenStaff` استفاده می‌کند و فقط نقش‌های `KITCHEN` یا `MANAGER` را می‌پذیرد. صف READY سرویس و API تحویل به `IsServiceStaff` و نقش‌های `SERVICE` یا `MANAGER` نیاز دارند. Kitchen نمی‌تواند سفارش را تکمیل کند. تحویل فقط برای سفارش پرداخت‌شده READY با تمام آیتم‌های READY مجاز است و `delivered_at`، `delivered_by` و `OrderActivity.ORDER_DELIVERED` ثبت می‌شوند. `is_staff` فقط دسترسی Django Admin را کنترل می‌کند.
