# تفکیک ماژول‌های Backend — مالکیت فعلی

**نسخه مرجع:** `main@5876477` - ۲۲ دسامبر ۲۰۲۶

مرزهای زیر ساختار واقعی Django Appها را توصیف می‌کنند، نه درخت پوشه پیشنهادی. Backend یک Modular Monolith است و همه Appها در یک Deployment اجرا می‌شوند.

| Django App | مالکیت | وابستگی/هماهنگی |
|---|---|---|
| `identity` | User سفارشی مشترک، فیلدهای هویتی، `staff_role` و Token Version | Django Auth |
| `customer_auth` | CSRF، OTP، SMS، صدور/تمدید/خروج و ابطال Token | `identity` و Redis |
| `catalog` | Category، MenuItem، Addon، MenuItemAddon، Ingredient و MenuItemIngredient | Django ORM و Media Storage |
| `tables` | RestaurantTable، Credential QR/دستی و TableSession | `identity` و Rate Limiter در Redis |
| `restaurant_settings` | پروفایل، ساعت کاری، Timezone، پذیرش سفارش و API مدیریتی Settings | Django ORM |
| `orders` | Checkout، Snapshot، Order/Item، Kitchen، Service و OrderActivity | Catalog، Tables، Restaurant Settings و Payments |
| `payments` | Payment، PaymentAttempt و Adapter زرین‌پال | Orders و API بیرونی زرین‌پال |
| `management` | Dashboard و Serializerهای مدیریتی و تجمیع URL | Domainهای Catalog، Tables، Identity و Settings |

## مفهوم‌هایی که App مستقل ندارند

- **Staff Access:** App جدا نیست. کارکنان از OTP مشترک استفاده می‌کنند و `identity.User.staff_role` یکی از مقادیر `CUSTOMER`، `KITCHEN`، `SERVICE` یا `MANAGER` را نگه می‌دارد. `IsKitchenStaff` نقش‌های KITCHEN/MANAGER و `IsServiceStaff` نقش‌های SERVICE/MANAGER را می‌پذیرند. `is_staff` فقط مجوز Django Admin است. مدیریت حساب‌های KITCHEN/SERVICE از API مدیریت Identity انجام می‌شود.
- **Notifications:** App مستقل نیست. Customer Auth سرویس SMS را فراخوانی می‌کند؛ Notification history/retry در مدل جدا وجود ندارد.
- **Cancellation/Refund:** مدل یا API فعلی ندارند؛ اسناد مدل‌سازی آن‌ها را به‌عنوان مفهوم آینده نگه می‌دارند.

## مرز و مالکیت پنل مدیریت

`management` قرارداد URL یکپارچه `/api/v1/management/` را فراهم می‌کند، اما مالک مدل‌های دامنه‌ای نیست. Dashboard و Read Modelهای مدیریتی در `management` قرار دارند؛ منطق تغییر داده در App مالک خود نگهداری می‌شود.

| حوزه | مالک Runtime | وضعیت |
|---|---|---|
| Dashboard | `management` | پیاده‌سازی‌شده؛ Read-only |
| Catalog و AddOn | `catalog` | Categories، Items، AddOn CRUD و `addon_links` |
| Tables / QR | `tables` | فهرست، ایجاد، کد دسترسی، فعال‌سازی، QR Rotate/Revoke |
| Staff | `identity` | ایجاد/ویرایش KITCHEN و SERVICE؛ Manager از مسیر مورداعتماد Provision می‌شود |
| Settings | `restaurant_settings` | GET/PATCH تنظیمات و تصاویر |
| Manager Orders | `orders` | API جست‌وجو/بررسی مدیریتی هنوز وجود ندارد |

## قواعد وابستگی در عمل

- Orders مالک Snapshot و وضعیت عملیاتی سفارش است و هنگام Checkout مقادیر جاری Catalog را می‌خواند.
- Orders اعتبارسنجی میز/نشست و Restaurant Settings را هماهنگ می‌کند.
- Payments مالک Request/Verify مربوط به Provider و PaymentAttempt است؛ تبدیل واحد Provider در Adapter انجام می‌شود.
- Redis فقط Store موقت است؛ PostgreSQL مالک داده‌های دائمی کسب‌وکار است.
- از Import دوری جلوگیری کنید و هماهنگی بین Appها را در Service function با ورودی‌های صریح نگه دارید.
