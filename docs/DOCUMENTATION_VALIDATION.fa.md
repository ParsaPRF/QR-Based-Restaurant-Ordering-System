# گزارش بررسی و همگام‌سازی مستندات

**Snapshot هدف:** `main` / `5876477` / ۲۲ دسامبر ۲۰۲۶
**ورودی بررسی:** `qr-documentation-input.zip` شامل Source Archive و Git Bundle
**Git:** تاریخچه قابل‌دسترسی شاخه main شامل ۹۹ Commit؛ مسیر First-parent شامل ۴۸ Commit
**روش بررسی:** تطبیق ایستای سورس، URL configuration، Router، Viewها، تنظیمات Docker و Git history.

## یافته‌های اصلاح‌شده

- مرجع Backend URL به‌روزرسانی شد و Endpointهای AddOn Management افزوده شدند.
- توضیح API Outline درباره AddOn از مدیریت صرفاً Django Admin به CRUD موجود مدیریت و قیمت‌گذاری در `MenuItemAddon` اصلاح شد.
- مرجع Frontend URL با مسیرهای موجود و نقش‌های CUSTOMER، KITCHEN، SERVICE و MANAGER هماهنگ شد.
- وضعیت فعلی Implementation Status با قابلیت‌های مدیریت Dashboard، Catalog، AddOn، Staff، Tables/QR و Settings هماهنگ شد.
- ساختار پروژه و معماری برای وجود Django App به نام `management` و اتصال واقعی Nginx/Vite/Django اصلاح شدند.
- `.env.example` برای Vite روی پورت واقعی `5137` به‌روزرسانی شد.
- راهنمای اجرای مستقیم بدون Docker افزوده شد؛ راهنمای Docker موجود در فهرست مستندات نگهداری شد.
- راهنمای OTP، JWT، CSRF، Refresh Cookie، TableSession و Checkout تکمیل شد.
- مرجع Handlerهای View/ API View تهیه شد.
- متن معرفی محصول، متن ارائه دانشگاهی، کتابچه فنی و تاریخچه توسعه افزوده شدند.

## مواردی که عمداً قابلیت تکمیل‌شده معرفی نشده‌اند

- مسیر React برای `/management/orders` و API مدیریتی تجمیعی سفارش‌ها وجود ندارد.
- CRUD کامل مواد اولیه از پنل React مدیریت وجود ندارد؛ Django Admin مسیر فعلی مدیریت است.
- Cancellation/Refund و پاک‌سازی خودکار پرداخت‌های معلق تکمیل نشده‌اند.
- آزمون دستی کامل UI، آزمون End-to-End واقعی Kavenegar/ZarinPal و Production Hardening در این Snapshot تأیید نشده‌اند.

## نتایج تست ثبت‌شده

نتایج زیر از آخرین اجرای گزارش‌شده کاربر روی Commit `5876477` ثبت شده‌اند؛ این بازبینی ZIP به‌تنهایی تست‌ها را دوباره اجرا نکرده است.

| بررسی | نتیجه گزارش‌شده |
|---|---|
| `python manage.py test` | ۲۶۱ تست، OK |
| `makemigrations --check --dry-run` | No changes detected |
| `spectacular --validate` | صفر Error و یک Warning نام Enum |
| `npm run lint` | موفق |
| `npm run build` | موفق با Warning غیرمسدودکننده Dynamic Import |
| Docker Build و Compose | Build موفق؛ Backend/DB/Redis سالم و Frontend Started |

## محدودیت بررسی

این سند گزارش بررسی ایستای Snapshot است. فرم‌های UI در مرورگر به‌صورت دستی تست نشده‌اند. تراکنش واقعی Sandbox و ارسال واقعی پیامک، امنیت Production، Backup/Restore و Monitoring نیز در این بسته به‌صورت عملی آزموده نشده‌اند.
