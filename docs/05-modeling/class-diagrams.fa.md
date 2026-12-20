# نمودار کلاس — هسته پیاده‌سازی‌شده و مفهوم‌های آینده

این نمودارها نماهای مفهومی‌اند. نمایش یک کلاس در بخش مفهوم‌های آینده، به معنی وجود Django Model یا جدول دیتابیس نیست.

## کلاس‌های هسته پیاده‌سازی‌شده

```mermaid
classDiagram
    class User {
      phone_number
      phone_verified_at
      token_version
      staff_role
    }
    class Category
    class MenuItem
    class Addon
    class MenuItemAddon
    class Ingredient
    class MenuItemIngredient
    class RestaurantTable
    class TableSession
    class RestaurantSettings
    class Order
    class OrderItem
    class OrderItemAddon
    class OrderActivity
    class Payment
    class PaymentAttempt
    class RevokedAccessToken
    Category "1" --> "0..*" MenuItem
    MenuItem "1" --> "0..*" MenuItemAddon
    MenuItem "1" --> "0..*" MenuItemIngredient
    Ingredient "1" --> "0..*" MenuItemIngredient
    Addon "1" --> "0..*" MenuItemAddon
    User "1" --> "0..*" Order
    RestaurantTable "1" --> "0..*" TableSession
    TableSession "1" --> "0..*" Order
    Order "1" --> "1..*" OrderItem
    OrderItem "1" --> "0..*" OrderItemAddon
    Order "1" --> "0..*" OrderActivity
    User "1" --> "0..*" OrderActivity
    OrderItem "0..1" --> "0..*" OrderActivity
    Order "1" --> "1" Payment
    Payment "1" --> "0..*" PaymentAttempt
    User "1" --> "0..*" RevokedAccessToken
```

## مفهوم‌های دامنه آینده (مدل فعلی نیستند)

`CancellationRequest`، `Refund`، Entityهای جداگانه `Role`/`Permission` کارکنان، `OrderStatusHistory`، `OrderItemStatusHistory`، `Notification`، `NotificationAttempt` و `NotificationTemplate` هنوز مفهومی‌اند. نقش‌های عملیاتی به‌صورت فیلد روی `User` هستند، نه مدل مستقل. `OTPChallenge` در Redis نگهداری می‌شود، نه PostgreSQL.

فایل Modelها و Migrationهای Django مرجع Schema واقعی‌اند.
