# طراحی مدل کاربر (Custom User Model)

## 1. هدف

مدل کاربر مسئول نگهداری هویت اصلی کاربران سیستم است.
این مدل به‌گونه‌ای طراحی شده است که مشتریان، کارکنان
و مدیران رستوران بتوانند از یک ساختار هویتی مشترک استفاده کنند.

## 2. تصمیم معماری

از AbstractUser در Django ارث‌بری می‌کنیم.

فیلد username حذف شده و شماره موبایل به‌عنوان شناسه
اصلی کاربر استفاده می‌شود.

تنظیم Django:

AUTH_USER_MODEL = "identity.User"

## 3. مشخصات مدل

- phone_number:
  شماره موبایل اجباری و یکتا با قالب E.164

- phone_verified_at:
  زمان تأیید شماره موبایل

- first_name:
  نام اختیاری

- last_name:
  نام خانوادگی اختیاری

- email:
  ایمیل اختیاری

- staff_role:
  نقش عملیاتی با مقادیر `CUSTOMER`، `KITCHEN`، `SERVICE` و `MANAGER` که توسط Permissionهای DRF در سطح برنامه enforce می‌شود.

سایر فیلدهای استاندارد AbstractUser حفظ می‌شوند.

## 4. احراز هویت

مشتری و کارکنان عملیاتی با شماره موبایل و جریان OTP مشترک وارد می‌شوند. ارسال و اعتبارسنجی OTP در اپلیکیشن `customer_auth` پیاده‌سازی شده است. پس از تأیید موفق، حساب مشترک `identity.User` ایجاد یا بازیابی می‌شود.

## 5. مدیریت کاربران و مجوزها

مدل User از گروه‌ها و مجوزهای استاندارد Django استفاده می‌کند.

is_staff:
اجازه ورود به Django Admin

is_superuser:
دسترسی مدیریتی کامل Django

فیلد `staff_role` نقش عملیاتی سطح بالا را مشخص می‌کند. `IsKitchenStaff` نقش‌های `KITCHEN` و `MANAGER` و `IsServiceStaff` نقش‌های `SERVICE` و `MANAGER` را می‌پذیرد. `is_staff` فقط اجازه ورود به Django Admin می‌دهد و `is_superuser` همه مجوزهای Django را اعطا می‌کند؛ هیچ‌کدام جایگزین `staff_role` نیستند.

## 6. مسئولیت‌های خارج از User Model

اطلاعات OTP، سفارش‌ها، پرداخت‌ها و پروفایل‌های اختصاصی
در مدل‌ها و ماژول‌های مستقل نگهداری خواهند شد.

## 7. محل پیاده‌سازی

backend/apps/identity/

فایل‌های اصلی:

- models.py
- managers.py
- validators.py
- admin.py
- tests.py

## 8. Migration

مدل سفارشی کاربر در اولین Migration اپلیکیشن Identity
ایجاد شده است.

تغییر AUTH_USER_MODEL پس از شروع Migrationهای پروژه
باید با احتیاط و همراه با بررسی وابستگی‌ها انجام شود.