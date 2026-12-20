# تصمیم‌های فناوری — مبنای فعلی

| موضوع | تصمیم / پیاده‌سازی فعلی |
|---|---|
| معماری | Modular Monolith با یک Backend جنگو |
| Frontend | React 19 + Vite 8 + React Router |
| Backend | Python 3.13 + Django 5.2.20 + DRF 3.18.3 |
| دیتابیس | PostgreSQL 17 |
| وضعیت موقت | Redis 8 برای OTP و Rate Limiting |
| API | REST/JSON نسخه‌دار زیر مسیر `/api/v1/` |
| احراز مشتری | OTP موبایل، User سفارشی، JWT Access و Refresh Cookie از نوع HttpOnly |
| سیاست Token | Access ده دقیقه، Refresh هفت روز، Rotation، Blacklist، بررسی Token Version و ابطال JTI برای Access |
| CSRF | CSRF Cookie/Token برای درخواست‌های POST احراز هویت همراه Cookie |
| دسترسی کارکنان | OTP موبایل مشترک به‌همراه `identity.User.staff_role`؛ `IsKitchenStaff` نقش‌های KITCHEN/MANAGER و `IsServiceStaff` نقش‌های SERVICE/MANAGER را می‌پذیرد. `is_staff` فقط برای Django Admin است. |
| وضعیت سفارش | REST Polling؛ صفحات فعلی مشتری و آشپزخانه هر پنج ثانیه Poll می‌کنند |
| SMS | آداپتور Kavenegar Verify Lookup؛ Docker Demo به‌صورت پیش‌فرض Console است |
| پرداخت | آداپتور ZarinPal REST API v4 با تنظیمات Sandbox/Production |
| زیرساخت | Docker Compose شامل PostgreSQL، Redis، Backend و Frontend با Nginx |

## سیاست OTP

- OTP شش‌رقمی با مولد رمزنگاری‌شده.
- TTL Challenge برابر ۱۲۰ ثانیه.
- مصرف یک‌باره و حداکثر پنج تلاش اعتبارسنجی.
- Cooldown ارسال مجدد برابر ۶۰ ثانیه.
- محدودیت هر شماره: پنج درخواست در ۱۵ دقیقه.
- محدودیت هر IP: پنجاه درخواست در ۱۵ دقیقه.
- Lua Scriptهای Redis، Verify و Rate Limit را اتمیک می‌کنند؛ قطع Redis باعث توقف امن جریان می‌شود.

## سیاست مالی

تمام مبالغ داخلی تومان صحیح و با Decimal ذخیره/محاسبه می‌شوند. آداپتور زرین‌پال تبدیل تومان به ریال را در مرز Provider انجام می‌دهد. هر Order یک Payment منطقی دارد و Retryها در PaymentAttempt ثبت می‌شوند.

## تصمیم‌های باز و کارهای آینده

- چرخه لغو و Refund، API بازپرداخت Provider و Audit History.
- سیاست انقضا/تطبیق Paymentهای معلق و نامعلوم.
- Permissionهای حداقلی و جزئی برای CRUD مدیریتی و پنل کامل React؛ کنترل نقش‌های عملیاتی Kitchen/Service از قبل پیاده‌سازی شده است.
- Background Job در صورت ایجاد نیاز واقعی زمان‌بندی/غیرهم‌زمان.
- Observability، Backup، نگهداری داده، Deployment و تنظیمات امنیتی Production.
- بررسی کفایت Polling در مقیاس مورد انتظار.

## مواردی که دیگر تصمیم باز نیستند

استفاده Redis برای OTP به معنی تصمیم‌گیری درباره Celery Broker نیست. رفتار JWT/Refresh مشتری پیاده‌سازی شده و تصمیم باز محسوب نمی‌شود. کد درخواست/Verify زرین‌پال موجود است؛ اجرای واقعی با حساب Sandbox یک آزمون خارجی است، نه انتخاب Provider.
