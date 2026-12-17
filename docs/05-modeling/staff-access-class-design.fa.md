# Staff Access — وضعیت فعلی و طراحی آینده

## پیاده‌سازی فعلی

در مخزن Django App مستقلی با نام `staff_access`، مدل `StaffUser`، مدل سفارشی `Role` یا رابطه Role/Permission وجود ندارد. حساب کارکنان در جدول مشترک `identity.User` نگهداری می‌شود. ورود OTP کارکنان از Customer Auth استفاده می‌کند. API آشپزخانه از `IsAdminUser` در DRF استفاده می‌کند که مقدار `is_staff` را بررسی می‌کند.

`is_superuser` اختیار مدیریتی گسترده Django است و نباید صرفاً برای دسترسی آشپزخانه به کاربر داده شود.

## محدودیت‌های فعلی

- هر کاربر دارای `is_staff=True` به API فهرست، تغییر وضعیت و تکمیل سفارش آشپزخانه دسترسی دارد.
- نقش مجزای `KITCHEN_STAFF` و `MANAGER` در برنامه Enforce نمی‌شود.
- کنترل Permission اختصاصی برای Catalog، Tables، Restaurant Settings، بررسی لغو و Refund وجود ندارد.
- تغییر وضعیت Order/OrderItem در مدل History جداگانه با `changed_by` ثبت نمی‌شود.

## جهت طراحی آینده

در شروع، Django Groups/Permissions ترجیح دارد. فقط اگر چارچوب مجوز جنگو پاسخ‌گو نبود Role Model سفارشی بساز. پیش از بازکردن عملیات مدیریتی به کارکنان، Permissionهای Least Privilege و سوابق Actor را مشخص کن.
