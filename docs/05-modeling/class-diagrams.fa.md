# نمودار کلاس — هسته پیاده‌سازی‌شده و مفهوم‌های آینده

این نمودارها نماهای مفهومی‌اند. نمایش یک کلاس در بخش مفهوم‌های آینده، به معنی وجود Django Model یا جدول دیتابیس نیست.

## کلاس‌های هسته پیاده‌سازی‌شده

```mermaid
classDiagram
    class User {
      phone_number
      phone_verified_at
      token_version
    }
    class Category
    class MenuItem
    class Addon
    class MenuItemAddon
    class RestaurantTable
    class TableSession
    class RestaurantSettings
    class Order
    class OrderItem
    class OrderItemAddon
    class Payment
    class PaymentAttempt
    class RevokedAccessToken
    Category "1" --> "0..*" MenuItem
    MenuItem "1" --> "0..*" MenuItemAddon
    Addon "1" --> "0..*" MenuItemAddon
    User "1" --> "0..*" Order
    RestaurantTable "1" --> "0..*" TableSession
    TableSession "1" --> "0..*" Order
    Order "1" --> "1..*" OrderItem
    OrderItem "1" --> "0..*" OrderItemAddon
    Order "1" --> "1" Payment
    Payment "1" --> "0..*" PaymentAttempt
    User "1" --> "0..*" RevokedAccessToken
```

## مفهوم‌های دامنه آینده (مدل فعلی نیستند)

`CancellationRequest`، `Refund`، `Role`/`Permission` تفصیلی کارکنان، `OrderStatusHistory`، `OrderItemStatusHistory`، `Notification`، `NotificationAttempt` و `NotificationTemplate` هنوز مفهومی‌اند. `OTPChallenge` در Redis نگهداری می‌شود، نه PostgreSQL.

فایل Modelها و Migrationهای Django مرجع Schema واقعی‌اند.
