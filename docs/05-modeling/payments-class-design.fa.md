# طراحی Payments — پیاده‌سازی فعلی

## `Payment`

رابطه OneToOne با `Order` دارد. مبلغ داخلی را به‌صورت Decimal و تومان صحیح، واحد `currency="TOMAN"`، وضعیت، Provider، زمان پرداخت و زمان‌های ثبت نگهداری می‌کند. Payment هم‌زمان با Order در Checkout ساخته می‌شود.

## `PaymentAttempt`

هر بار آغاز پرداخت یا Retry Provider یک رکورد جدید متصل به همان Payment می‌سازد. شماره تلاش، Idempotency Key، Provider با مقدار `zarinpal`، Authority، Reference درگاه، مبلغ/واحد Provider، وضعیت، داده‌های Request/Response پالایش‌شده و زمان Verify در آن ثبت می‌شوند.

وضعیت‌های فعلی Attempt: `INITIATED`، `REDIRECTED`، `VERIFYING`، `SUCCESS`، `FAILED` و `UNKNOWN`.

## آداپتور زرین‌پال — پیاده‌سازی شده

- عملیات Request و Verify برای REST API v4.
- انتخاب Endpointهای Sandbox/Production از تنظیمات.
- تبدیل مبلغ داخلی تومان صحیح به ریال در مرز Adapter با ضریب ۱۰.
- تطبیق Callback با Authority ذخیره‌شده و Verify سمت سرور.
- Verify موفق، وضعیت Payment/Order را تغییر می‌دهد؛ Return مرورگر به‌تنهایی پرداخت را موفق نمی‌کند.
- نتیجه انتقال نامعلوم (`UNKNOWN`) نباید موجب Retry کور شود.

## پیاده‌سازی‌نشده

مدل `Refund`، عملیات درخواست/Verify بازپرداخت، Callback بازپرداخت و API مربوط وجود ندارد. طراحی قبلی Refund کامل یک نیازمندی آینده است، نه قابلیت فعلی Payments. اعتبارنامه Sandbox/Production و تراکنش واقعی نیازمند آزمون خارجی‌اند.
