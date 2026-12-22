# طراحی و وضعیت پنل مدیریت React

**وضعیت Snapshot:** پیاده‌سازی شده و روی `main@5876477` در ۲۲ دسامبر ۲۰۲۶ ادغام شده است. این سند وضعیت فعلی را از قابلیت‌های آینده جدا می‌کند.

## هدف و مرز پنل

پنل مدیر در مسیر `/management` رابط اصلی عملیات روزمره مدیر رستوران است. Django Admin برای پشتیبانی فنی، عملیات Superuser و تنظیماتی که هنوز رابط مدیریتی اختصاصی ندارند، حفظ شده است. مدیر عملیاتی با `staff_role=MANAGER` شناخته می‌شود و الزاماً `is_staff` یا `is_superuser` نیست.

## Routeها و وضعیت

| مسیر | صفحه | وضعیت فعلی |
|---|---|---|
| `/management/login` | ورود مدیر | پیاده‌سازی‌شده؛ OTP و بررسی نقش Manager |
| `/management` | Dashboard | پیاده‌سازی‌شده؛ خلاصه خواندنی عملیات |
| `/management/catalog` | کاتالوگ | پیاده‌سازی‌شده؛ دسته‌بندی، غذا، AddOn و ارتباط افزودنی با غذا |
| `/management/tables` | میزها و QR | پیاده‌سازی‌شده؛ فهرست، ایجاد/ویرایش، کد دسترسی، فعال/غیرفعال، Rotate و Revoke QR |
| `/management/staff` | کارکنان | پیاده‌سازی‌شده؛ ایجاد/ویرایش/غیرفعال‌سازی KITCHEN و SERVICE |
| `/management/settings` | تنظیمات رستوران | پیاده‌سازی‌شده؛ پروفایل، تصاویر، تماس، ساعت کاری، Timezone و پذیرش سفارش |
| `/management/orders` | مدیریت سفارش‌ها | پیاده‌سازی‌نشده؛ Route و API مدیریتی تجمیعی ندارد |

مدیریت مواد اولیه در این پنل CRUD کامل ندارد و از Django Admin انجام می‌شود.

## APIها و Domain مالک

| حوزه | API اصلی | Domain مالک |
|---|---|---|
| Dashboard | `GET /api/v1/management/dashboard/` | `management` |
| Categories | `/api/v1/management/catalog/categories/` | `catalog` |
| Menu Items | `/api/v1/management/catalog/items/` | `catalog` |
| AddOns | `/api/v1/management/catalog/addons/` | `catalog` |
| Tables / QR | `/api/v1/management/tables/` | `tables` |
| Staff | `/api/v1/management/staff/` | `identity` |
| Settings | `GET, PATCH /api/v1/management/settings/` | `restaurant_settings` |

همه Endpointهای مدیریت به Access JWT معتبر و نقش فعال `MANAGER` نیاز دارند. Backend مجوز `IsManager` را اعمال می‌کند؛ Route Guard فرانت‌اند صرفاً برای تجربه کاربری است.

## ورود و Provision مدیر

۱. حساب Manager باید از مسیر مورداعتماد ایجاد/Provision شود و فعال باشد.
۲. مدیر از `/management/login` با OTP وارد می‌شود.
۳. Frontend `GET /api/v1/customer-auth/staff/me/` را می‌خواند و نقش دقیق `MANAGER` را لازم دارد.
۴. OTP برای شماره ناشناخته ممکن است حساب CUSTOMER بسازد؛ این رفتار به‌معنی ایجاد Manager نیست.
۵. API مدیریت Staff فقط `KITCHEN` و `SERVICE` را ایجاد می‌کند و حساب CUSTOMER را به Staff تبدیل نمی‌کند.

## AddOn و مدل قیمت

رکورد `Addon` نام، توضیح و وضعیت فعال‌بودن را نگه می‌دارد. اتصال آن به هر غذا از `MenuItemAddon` عبور می‌کند که قیمت، دسترسی و ترتیب نمایش مختص همان غذا را ذخیره می‌کند. ورودی `addon_links` در ایجاد/ویرایش MenuItem برای تنظیم این روابط استفاده می‌شود.

## محدودیت‌ها و توسعه آینده

- صفحه جست‌وجو/بررسی سفارش‌ها و API مدیریتی آن هنوز وجود ندارد.
- CRUD مواد اولیه در پنل React باید در صورت نیاز محصول طراحی و پیاده‌سازی شود.
- گزارش درآمد، حسابداری، Inventory، Multi-branch و Refund در محدوده این پنل فعلی نیستند.
- مدیریت حساب‌های CUSTOMER، ساخت Manager توسط Manager عملیاتی و اعطای مجوز Django Admin در UI Staff مجاز نیست.

## اصول طراحی

- رابط فارسی، RTL و Responsive؛ فرم‌ها باید Loading، خطای فیلد، خطای سرور و موفقیت را نشان دهند.
- عملیات حساس مانند Rotate/Revoke QR، غیرفعال‌کردن میز و تغییر وضعیت کارمند باید تأیید روشن داشته باشد.
- تغییرات Backend از Serializer و Service دامنه مالک عبور می‌کنند تا Constraintهای مدل رعایت شوند.
- جزئیات Routeها در `frontend/VALID_URLS.md` و `backend/VALID_URLS.md` و توضیح Viewها در `../09-reference/view-function-reference.fa.md` ثبت شده‌اند.
