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
