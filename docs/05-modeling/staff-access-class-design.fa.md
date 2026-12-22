# دسترسی کارکنان — پیاده‌سازی فعلی و محدوده توسعه آینده

**نسخه مرجع:** `main@5876477`، ۲۲ دسامبر ۲۰۲۶

## مدل هویت و نقش‌ها

حساب مشتری و کارکنان در مدل مشترک `identity.User` نگهداری می‌شود. ورود کارکنان و مدیر از سرویس OTP موجود در `customer_auth` استفاده می‌کند؛ ثبت‌نام عمومی برای کارکنان و مشتریان به‌عنوان مسیر ساخت حساب Staff وجود ندارد و حساب عملیاتی باید از قبل Provision شود.

فیلد `staff_role` چهار مقدار دارد:

- `CUSTOMER`: نقش پیش‌فرض برای حساب مشتری.
- `KITCHEN`: مشاهده صف آشپزخانه و تغییر وضعیت آماده‌سازی آیتم‌ها.
- `SERVICE`: مشاهده سفارش‌های آماده و ثبت تحویل.
- `MANAGER`: دسترسی به پنل React مدیریت و مجوز دسترسی به عملیات Kitchen و Service.

`GET /api/v1/customer-auth/staff/me/` نقش حساب احراز‌شده را برمی‌گرداند و حساب CUSTOMER پاسخ 403 می‌گیرد. Backend در هر درخواست مجوز را بررسی می‌کند؛ پنهان‌کردن صفحه در React جایگزین Permission سمت سرور نیست.

- `IsKitchenStaff` نقش‌های `KITCHEN` و `MANAGER` را می‌پذیرد.
- `IsServiceStaff` نقش‌های `SERVICE` و `MANAGER` را می‌پذیرد.
- `IsManager` فقط کاربر فعال با نقش دقیق `MANAGER` را برای API مدیریت می‌پذیرد.

## مدیریت کارکنان و ایجاد حساب‌ها

پنل مدیریت React در `/management/staff` فهرست، ایجاد، ویرایش و غیرفعال‌سازی حساب‌های عملیاتی را پشتیبانی می‌کند. API مدیریت کارکنان فقط نقش‌های `KITCHEN` و `SERVICE` را ایجاد یا مدیریت می‌کند؛ حساب `MANAGER` از این API ساخته یا به آن تبدیل نمی‌شود و باید از مسیر مورداعتماد Provision شود.

APIهای کارکنان:

- `GET, POST /api/v1/management/staff/`
- `GET, PATCH /api/v1/management/staff/{user_id}/`

تغییر نقش یا غیرفعال‌سازی حساب باعث بی‌اعتبارشدن نشست‌های قبلی از طریق `token_version` می‌شود.

سه مفهوم باید جدا بمانند:

- `staff_role`: نقش عملیاتی محصول و مبنای Permissionهای API.
- `is_staff`: اجازه ورود به Django Admin.
- `is_superuser`: اختیار مدیریتی کامل Django Admin.

کارمند عادی برای استفاده از صفحات Kitchen یا Service به `is_staff=True` یا دسترسی Superuser نیاز ندارد.

## ثبت رویداد و تحویل

مدل `OrderActivity` رویدادهای `ITEM_STATUS_CHANGED`، `ORDER_READY` و `ORDER_DELIVERED` را با Actor، Order، آیتم اختیاری، وضعیت قبل/بعد و زمان ثبت می‌کند. مدل Order نیز `ready_at`، `delivered_at` و `delivered_by` را نگه می‌دارد. فقط Service/Manager مجاز به ثبت تحویل سفارش READY هستند؛ Kitchen وضعیت آماده‌سازی آیتم‌ها را جلو می‌برد.

## محدودیت‌ها و توسعه آینده

- پنل React مدیریت در نسخه فعلی Dashboard، Catalog، AddOn، Staff، Tables/QR و Restaurant Settings را پوشش می‌دهد؛ صفحه مدیریت سفارش‌ها در `/management/orders` و API جست‌وجوی سفارش مدیر وجود ندارد.
- CRUD کامل مواد اولیه در پنل React مدیریت موجود نیست و مسیر مدیریت فعلی آن‌ها Django Admin است.
- `OrderActivity` تاریخچه گردش سفارش است؛ جایگزین سامانه مستقل Notification/NotificationAttempt یا Audit جامع تغییرات همه دامنه نیست.
- نقش `MANAGER` دسترسی مدیریتی مشخصی دارد، اما برای عملیات مدیریتی آینده باید Permissionهای جزئی، Least Privilege و Audit مستقل هر دامنه تعریف شوند.
