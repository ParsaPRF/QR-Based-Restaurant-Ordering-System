# تفکیک ماژول‌های Backend — مالکیت فعلی

مرزهای زیر ساختار واقعی Django Appها را توصیف می‌کنند، نه درخت پوشه پیشنهادی.

| Django App | مالکیت | وابستگی/هماهنگی |
|---|---|---|
| `identity` | User سفارشی مشترک، فیلدهای هویتی و `staff_role` عملیاتی | چارچوب Auth جنگو |
| `customer_auth` | سیاست/اعتبارسنجی OTP، فراخوانی سرویس SMS، صدور/تمدید/خروج و ابطال Token | `identity` و Redis |
| `catalog` | Category، MenuItem، Addon و MenuItemAddon | Django ORM و Media Storage |
| `tables` | RestaurantTable، Credential QR/دستی و TableSession | `identity` و Rate Limiter در Redis |
| `restaurant_settings` | تنظیمات تک‌نمونه ساعت کاری/Timezone/پذیرش سفارش | Django ORM |
| `orders` | Checkout، Snapshot، Order/Item و API مشتری/آشپزخانه | Catalog، Tables، Restaurant Settings و Payments |
| `payments` | Payment، PaymentAttempt و آداپتور زرین‌پال | Orders و API بیرونی زرین‌پال |

## مفهوم‌هایی که مرز ماژول مستقل ندارند

- **Staff Access:** App جدا نیست. کارکنان از جریان OTP مشترک استفاده می‌کنند و `identity.User.staff_role` یکی از مقادیر `CUSTOMER`، `KITCHEN`، `SERVICE` یا `MANAGER` را نگه می‌دارد. `IsKitchenStaff` نقش‌های `KITCHEN`/`MANAGER` و `IsServiceStaff` نقش‌های `SERVICE`/`MANAGER` را می‌پذیرند. `is_staff` فقط مجوز ورود به Django Admin است. Permissionهای جزئی برای عملیات CRUD مدیریتی هنوز کار آینده‌اند.
- **Notifications:** App مستقل نیست. Customer Auth مستقیماً سرویس SMS خود را صدا می‌زند. تولید/اعتبارسنجی OTP همچنان مالکیت Customer Auth است.
- **Cancellation/Refund:** مدل یا API فعلی ندارند. جداسازی مفهومی در اسناد مدل‌سازی، هدف طراحی آینده است.

## قواعد وابستگی در عمل

- Orders مالک Snapshot و وضعیت عملیاتی سفارش است و هنگام Checkout مقادیر جاری Catalog را می‌خواند.
- Orders اعتبارسنجی میز/نشست و Restaurant Settings را هماهنگ می‌کند.
- Payments مالک Request/Verify مربوط به Provider و PaymentAttempt است؛ تبدیل واحد Provider نباید در Orders انجام شود.
- Redis فقط Store موقت است؛ PostgreSQL مالک داده‌های دائمی کسب‌وکار است.
- از Import دوری جلوگیری کن و هماهنگی بین Appها را در Service function با ورودی‌های صریح نگه دار.

## مرز مدیریتی برنامه‌ریزی‌شده (هنوز پیاده‌سازی نشده)

Django App پیشنهادی `management` مسئول Dashboard و قابلیت‌های واقعاً تجمیعی مدیریتی است؛ این App نباید مدل‌ها یا CRUD دامنه‌های دیگر را در خود تکرار کند. قرارداد Route یکپارچه زیر `/api/v1/management/` قرار می‌گیرد، اما مالکیت View، Serializer، اعتبارسنجی و Service هر قابلیت در Domain مربوط باقی می‌ماند.

| بخش مدیریتی | مالک Backend | مسئولیت |
|---|---|---|
| Dashboard | `management` | تجمیع Read-only آمار Orders، Catalog، Tables و Restaurant Settings |
| Catalog | `catalog/management_api/` | CRUD دسته‌بندی، غذا، مواد اولیه، افزودنی و روابط آن‌ها |
| Tables | `tables/management_api/` | مدیریت میز، فعال‌سازی، کد دسترسی و عملیات QR |
| Staff | `identity/management_api/` | مدیریت حساب و نقش‌های عملیاتی با محدودیت Least Privilege |
| Orders | `orders/management_api/` | جست‌وجو و مشاهده مدیریتی سفارش‌ها؛ تغییر وضعیت فقط از گردش‌کار مجاز فعلی |
| Settings | `restaurant_settings/management_api/` | تغییر تنظیمات و اطلاعات رستوران |

`management/urls.py` می‌تواند URLهای Domainها را زیر یک Prefix مشترک تجمیع کند؛ تجمیع URL به معنی انتقال مالکیت منطق به App مدیریت نیست. مسیرهای بالا هدف طراحی‌اند و هنوز در Runtime ثبت نشده‌اند.
