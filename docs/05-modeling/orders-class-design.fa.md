# طراحی Orders — پیاده‌سازی فعلی

## `Order`

در `backend/apps/orders/models.py` پیاده‌سازی شده است.

- کلید اصلی UUID.
- Foreign Key به Customer، RestaurantTable و TableSession.
- فیلدهای `status`، `subtotal`، `total`، `currency` با مقدار `TOMAN` و `customer_note`.
- فیلدهای `idempotency_key` و `checkout_fingerprint` برای Retry امن Checkout.
- زمان‌های `created_at` و `updated_at`.
- هر Order از طریق رابطه OneToOne در `Payment.order` یک Payment منطقی دارد.

وضعیت‌های فعلی Order شامل `PENDING_PAYMENT`، `QUEUED`، `IN_PREPARATION`، `READY`، `COMPLETED`، `CANCELLATION_REQUESTED`، `CANCELLED` و `EXPIRED` است. سه مقدار آخر هنوز Workflow اجرایی لغو یا انقضای خودکار ندارند.

## `OrderItem`

- UUID، رابطه با Order و Foreign Key به MenuItem.
- Snapshot نام غذا، قیمت واحد، تعداد، مبلغ خط، توضیحات مشتری، وضعیت و زمان‌ها.
- وضعیت‌های آیتم دقیقاً `QUEUED`، `IN_PREPARATION` و `READY` هستند.
- `COMPLETED` وضعیت سطح Order است، نه آیتم.

## `OrderItemAddon`

`MenuItemAddon` انتخاب‌شده، Snapshot نام/قیمت افزودنی، تعداد و مبلغ خط را نگه می‌دارد. انتخاب یک غذا با پیکربندی AddOn متفاوت در OrderItem جدا ذخیره می‌شود.

## سرویس Checkout

`create_order_from_checkout` موارد زیر را اعتبارسنجی می‌کند:

- Idempotency-Key معتبر، غیرخالی و با طول محدود؛
- TableSession فعال و متصل به مشتری احراز‌شده؛
- `orders_enabled` و ساعت کاری محلی رستوران؛
- دسترسی و قیمت جاری MenuItem و MenuItemAddon؛
- تعدادهای مثبت و مبلغ محاسبه‌شده.

Order، آیتم‌ها، Snapshotها و Payment اولیه به‌صورت اتمیک ذخیره می‌شوند. ارتباط شبکه‌ای با Gateway پس از پایان Transaction انجام می‌شود. تکرار Key و Payload یکسان، Order/Payment اصلی را برمی‌گرداند؛ استفاده دوباره از Key با Fingerprint متفاوت رد می‌شود.

## API آشپزخانه

فقط Payment دارای `Payment.Status.SUCCESS` برای صف آشپزخانه واجد شرایط است. APIهای کارکنان از Django `IsAdminUser` (`is_staff`) استفاده می‌کنند. انتقال وضعیت آیتم `QUEUED → IN_PREPARATION → READY` است. وقتی همه آیتم‌ها READY شوند، Order نیز READY می‌شود و Staff می‌تواند آن را تکمیل کند.

## پیاده‌سازی‌نشده

در App فعلی Orders مدل `CancellationRequest`، تاریخچه وضعیت Order/Item، API لغو، رابطه Refund یا انقضای خودکار پرداخت معلق وجود ندارد. این‌ها کار آینده‌اند؛ حتی اگر Enum یا نمودار مفهومی به آن‌ها اشاره کند.
