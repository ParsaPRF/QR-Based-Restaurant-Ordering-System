# ERD — تصویر Schema پیاده‌سازی‌شده و حوزه آینده

این فایل راهنمای ERD مفهومی است. نمودار زیر عمداً فقط موجودیت‌های اصلی **پیاده‌سازی‌شده** را نشان می‌دهد و ادعا نمی‌کند تمام مفهوم‌های طراحی‌شده جدول دیتابیس دارند.

```mermaid
erDiagram
    USER ||--o{ ORDER : places
    CATEGORY ||--o{ MENU_ITEM : groups
    MENU_ITEM ||--o{ MENU_ITEM_ADDON : offers
    ADDON ||--o{ MENU_ITEM_ADDON : linked
    RESTAURANT_TABLE ||--o{ TABLE_SESSION : creates
    USER o|--o{ TABLE_SESSION : attached_to
    RESTAURANT_TABLE ||--o{ ORDER : identifies
    TABLE_SESSION ||--o{ ORDER : context_for
    ORDER ||--|{ ORDER_ITEM : contains
    MENU_ITEM ||--o{ ORDER_ITEM : source
    ORDER_ITEM ||--o{ ORDER_ITEM_ADDON : selects
    ORDER ||--|| PAYMENT : has
    PAYMENT ||--o{ PAYMENT_ATTEMPT : attempts
    USER ||--o{ REVOKED_ACCESS_TOKEN : revokes
```

## موجودیت‌های پیاده‌سازی‌شده

`identity.User`، `customer_auth.RevokedAccessToken`، `catalog.Category`، `catalog.MenuItem`، `catalog.Addon`، `catalog.MenuItemAddon`، `tables.RestaurantTable`، `tables.TableSession`، `restaurant_settings.RestaurantSettings`، `orders.Order`، `orders.OrderItem`، `orders.OrderItemAddon`، `payments.Payment` و `payments.PaymentAttempt`.

## Constraintهای مهم

- رابطه `Payment.order` از نوع OneToOne است؛ هر Order یک Payment منطقی دارد.
- `PaymentAttempt` بر اساس ترکیب (`payment`، `attempt_number`) و Idempotency Key یکتا است.
- Order به Customer، Table و TableSession مرتبط است؛ مقادیر مالی و تعدادهای آیتم دارای Constraint مثبت/غیرمنفی‌اند.
- `MenuItemAddon` برای هر جفت (`menu_item`، `addon`) یکتا است.
- Token خام QR و نشست ذخیره نمی‌شود و فقط Digest آن نگهداری می‌شود.
- پول با Decimal و تومان صحیح است؛ مبلغ و واحد Provider در Attempt ذخیره می‌شود.

## مفهوم‌های آینده که جدول فعلی ندارند

`CancellationRequest`، `Refund`، موجودیت‌های تاریخچه وضعیت، Role/Permission کارکنان و تاریخچه Notification در Schema فعلی وجود ندارند. `OTPChallenge` داده Redis است، نه جدول رابطه‌ای.

قبل از استفاده از ERD مفهومی به‌عنوان برنامه Migration، آن را با `backend/apps/*/models.py` و Migrationها تطبیق بده.
