# مدل دامنه — موجودیت‌های فعلی و مفهوم‌های آینده

## موجودیت‌های واقعی Django

| App | موجودیت‌های پیاده‌سازی‌شده | توضیح |
|---|---|---|
| Identity | `User` | Custom `AbstractUser`، شماره یکتا، `phone_verified_at` و `token_version` |
| Customer Auth | `RevokedAccessToken` | OTP Challenge وضعیت Redis است و ORM Model نیست |
| Catalog | `Category`، `Addon`، `MenuItem`، `MenuItemAddon` | نام فعلی کد برای Food برابر `MenuItem` و رابطه Food/AddOn برابر `MenuItemAddon` است |
| Tables | `RestaurantTable`، `TableSession` | Digest توکن QR، کد دسترسی و نشست نگهداری می‌شود |
| Restaurant Settings | `RestaurantSettings` | رکورد Singleton، بازه ساعت کاری مشترک و Timezone |
| Orders | `Order`، `OrderItem`، `OrderItemAddon` | Snapshot نام/قیمت و Idempotency در Checkout |
| Payments | `Payment`، `PaymentAttempt` | یک Payment برای هر Order؛ Retryها Attempt هستند |

## روابط اصلی

- `Category` رابطه یک‌به‌چند با `MenuItem` دارد.
- `MenuItem` و `Addon` از طریق `MenuItemAddon` رابطه چندبه‌چند دارند؛ این رابطه قیمت و دسترسی اختصاصی خودش را نگه می‌دارد.
- `RestaurantTable` در طول زمان چند `TableSession` و `Order` دارد.
- `User` می‌تواند چند Order داشته باشد؛ هر سفارش به یک میز و یک TableSession متصل است.
- `Order` چند `OrderItem` دارد و هر آیتم می‌تواند `OrderItemAddon` داشته باشد.
- `Order` با `Payment` رابطه یک‌به‌یک و `Payment` با `PaymentAttempt` رابطه یک‌به‌چند دارد.

## مفهوم‌هایی که هنوز Entity پیاده‌سازی‌شده نیستند

- `OTPChallenge`: موقتاً در Redis ذخیره و اتمیک مصرف می‌شود؛ مدل PostgreSQL ندارد.
- `StaffUser`، `Role` و `Permission`: حساب کارکنان همان `identity.User` است و دسترسی با `is_staff` کنترل می‌شود.
- `CancellationRequest`، `Refund`، `OrderStatusHistory` و `OrderItemStatusHistory`: طراحی مفهومی/آینده‌اند.
- `Notification`، `NotificationAttempt` و `NotificationTemplate`: App/Model مستقل وجود ندارد؛ OTP از Service داخل Customer Auth ارسال می‌شود.

## قواعد دامنه منعکس‌شده در کد

- Checkout فقط شناسه و تعداد را می‌پذیرد و به قیمت ارسالی Client اعتماد نمی‌کند.
- نام و قیمت Food و AddOn برای Order تاریخی Snapshot می‌شود.
- هر Checkout یک Order مستقل و یک Payment منطقی ایجاد می‌کند.
- PaymentAttemptها جدا ثبت می‌شوند و به همان Payment متصل‌اند.
- فقط پرداخت Verifyشده و موفق در Query آشپزخانه برمی‌گردد.
- وضعیت آماده‌سازی `OrderItem` مستقل از وضعیت تجمیعی `Order` است.
- مبالغ داخلی تومان صحیح و Decimal هستند.

برای وضعیت دقیق، [ماتریس پیاده‌سازی](../02-requirements/implementation-status.fa.md) و [ERD](erd.fa.md) را ببین. برای Schema واقعی، Model و Migrationهای Django مرجع‌اند.
