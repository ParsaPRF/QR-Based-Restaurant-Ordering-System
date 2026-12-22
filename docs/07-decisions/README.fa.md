# سوابق تصمیم معماری (Architecture Decision Records)

| ADR | تصمیم | وضعیت |
|---|---|---|
| 0001 | Modular Monolith | پذیرفته‌شده |
| 0002 | React + Django/DRF + PostgreSQL | پذیرفته‌شده |
| 0003 | Verify موفق پرداخت پیش از نمایش در آشپزخانه | پذیرفته‌شده |
| 0004 | Polling برای وضعیت سفارش در MVP | پذیرفته‌شده / پیاده‌سازی‌شده |
| 0005 | حساب دائمی مشتری با OTP | پذیرفته‌شده / پیاده‌سازی‌شده |
| 0006 | تومان به‌عنوان واحد داخلی و Gateway Adapter | پذیرفته‌شده؛ آداپتور زرین‌پال پیاده‌سازی شده |
| 0007 | Custom Django User | پذیرفته‌شده / پیاده‌سازی‌شده |
| 0008 | Redis برای OTP و Rate Limiting | پذیرفته‌شده / پیاده‌سازی‌شده |
| 0009 | مرز پنل React مدیریت و Backend Management | پذیرفته‌شده و در `main@5876477` پیاده‌سازی شده؛ محدودیت‌ها در سند طراحی پنل |

## تصمیم‌های باز

- Permissionهای Least Privilege و جزئی برای CRUD مدیریتی و پنل کامل React. مرجع ثبت تحویل مشخص و پیاده‌سازی شده است: `SERVICE` و `MANAGER`.
- شرایط لغو و چرخه Refund و پشتیبانی Provider.
- انقضای Pending Payment و سیاست تطبیق نتیجه نامعلوم.
- Deployment، پایش، Backup/Restore و نگهداری داده در Production.
- کفایت Polling در مقیاس مورد انتظار.

رفتار JWT/Refresh مشتری و آداپتور Request/Verify زرین‌پال پیاده‌سازی شده‌اند و دیگر تصمیم باز انتخاب Token یا Provider نیستند. تراکنش واقعی Sandbox همچنان به Credential و آزمون خارجی نیاز دارد.
