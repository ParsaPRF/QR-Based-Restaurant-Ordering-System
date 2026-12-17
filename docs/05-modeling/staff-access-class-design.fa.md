# دسترسی کارکنان — پیاده‌سازی فعلی و محدوده توسعه آینده

## پیاده‌سازی فعلی

حساب مشتری و کارکنان در مدل مشترک `identity.User` نگهداری می‌شود. ورود کارکنان از سرویس OTP موجود در Customer Auth استفاده می‌کند؛ ثبت‌نام عمومی کارکنان وجود ندارد و حساب باید از Django Admin ساخته شود.

فیلد `staff_role` چهار مقدار دارد:

- `CUSTOMER`: نقش پیش‌فرض برای حساب مشتری.
- `KITCHEN`: مشاهده صف آشپزخانه و تغییر وضعیت آیتم‌ها.
- `SERVICE`: مشاهده سفارش‌های آماده و ثبت تحویل.
- `MANAGER`: دسترسی عملیاتی به هر دو گردش Kitchen و Service.

`GET /api/v1/customer-auth/staff/me/` نقش حساب احراز‌شده را برمی‌گرداند و حساب CUSTOMER پاسخ 403 می‌گیرد. APIها مستقل از مخفی‌سازی UI، Permission سمت سرور دارند: `IsKitchenStaff` برای KITCHEN/MANAGER و `IsServiceStaff` برای SERVICE/MANAGER.

`is_staff` و `is_superuser` همچنان مجوزهای Django Admin هستند؛ آن‌ها را برای اعطای دسترسی عملیاتی کارکنان روشن نکنید. کارکنان عادی نباید صرفاً برای کار در Kitchen/Service به Django Admin یا Superuser دسترسی پیدا کنند.

## ثبت رویداد و تحویل

مدل `OrderActivity` رویدادهای `ITEM_STATUS_CHANGED`، `ORDER_READY` و `ORDER_DELIVERED` را با Actor، Order، آیتم اختیاری، وضعیت قبل/بعد و زمان ثبت می‌کند. مدل Order نیز `ready_at`، `delivered_at` و `delivered_by` را نگه می‌دارد. فقط Service/Manager مجاز به ثبت تحویل سفارش READY هستند؛ Kitchen فقط وضعیت آماده‌سازی آیتم‌ها را جلو می‌برد.

## محدودیت‌ها و توسعه آینده

- پنل مدیریتی React و عملیات مدیریت منو، میز، تنظیمات، کارکنان و Refund در این MVP پیاده‌سازی نشده‌اند؛ این عملیات همچنان از Django Admin انجام می‌شوند.
- نقش MANAGER در حال حاضر دسترسی عملیاتی مشترک Kitchen/Service دارد و به معنی پنل مدیریت کامل یا Permissionهای جزئی مدیریتی نیست.
- `OrderActivity` تاریخچه گردش سفارش است؛ جایگزین سامانه مستقل Notification/NotificationAttempt یا Audit جامع تغییرات همه دامنه نیست.
- پیش از اضافه‌کردن عملیات مدیریتی، مرزهای Least Privilege، Permissionهای Catalog/Tables/Settings، و گزارش‌گیری Audit برای هر عملیات باید جداگانه تعریف شوند.
