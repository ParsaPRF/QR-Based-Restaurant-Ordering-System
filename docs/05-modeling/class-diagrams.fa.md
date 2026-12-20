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

## کلاس‌های برنامه مدیریت (طرح آینده؛ نه مدل دیتابیس)

نمودار زیر کلاس‌های کاربردی پیشنهادی برای Dashboard را نشان می‌دهد. `DashboardSummary` یک DTO محاسباتی است، نه Django Model؛ هیچ جدول یا Migration جدیدی از این نمودار نتیجه نمی‌شود. View و Permission نیز کلاس‌های اجرایی پیشنهادی‌اند و تا زمان پیاده‌سازی در Runtime وجود ندارند. `IsManager` مجوز مشترک تمام Endpointهای مدیریتی در App مدیریت و Domainهای مالک است؛ یال رسم‌شده به View داشبورد فقط یک نمونه از کاربرد آن را نشان می‌دهد. شمارش غذای فعال نیز به فعال‌بودن Category وابسته است.

```mermaid
classDiagram
    namespace Management {
      class ManagementDashboardView
      class ManagementDashboardService
      class ManagementDashboardSerializer
      class DashboardSummary <<DTO>> {
        business_date
        generated_at
        today_order_count
        pending_payment_count
        queued_count
        in_preparation_count
        ready_count
        completed_today_count
        active_menu_item_count
        active_table_count
        orders_enabled
        opening_time
        closing_time
        timezone
      }
    }
    namespace Identity {
      class User {
        staff_role
        is_active
      }
      class IsManager <<DRF Permission>>
    }
    namespace Orders {
      class Order {
        status
        created_at
        delivered_at
      }
    }
    namespace Catalog {
      class MenuItem {
        is_available
      }
      class Category {
        is_active
      }
    }
    MenuItem "*" --> "1" Category : belongs to
    namespace Tables {
      class RestaurantTable {
        is_active
      }
    }
    namespace RestaurantSettingsDomain {
      class RestaurantSettings {
        opening_time
        closing_time
        timezone
        orders_enabled
      }
    }
    ManagementDashboardView ..> IsManager : requires
    ManagementDashboardView --> ManagementDashboardService : requests summary
    ManagementDashboardView ..> ManagementDashboardSerializer : serializes response
    ManagementDashboardService ..> DashboardSummary : builds in memory
    ManagementDashboardService ..> Order : read-only aggregates
    ManagementDashboardService ..> MenuItem : active item count
    ManagementDashboardService ..> RestaurantTable : active table count
    ManagementDashboardService ..> RestaurantSettings : hours and order intake
    IsManager ..> User : checks active MANAGER role
```

این نمودار فقط کلاس‌های مرکزی Dashboard را مدل می‌کند و ERD یا فهرست کامل کلاس‌های CRUD نیست. `IsManager` باید در تمام Endpointهای مدیریتی، از جمله APIهای Domainهای مالک، استفاده شود؛ نمایش رابطه آن با `ManagementDashboardView` صرفاً برای خوانایی نمودار است. شمارش `active_menu_item_count` از رابطه MenuItem با Category فعال استفاده می‌کند. APIهای CRUD هر حوزه در Package مدیریتی همان Domain قرار می‌گیرند؛ صفحه Orders در نسخه اول فقط خواندنی است. برای جزئیات، [طراحی کلاس‌های مدیریت](management-class-design.fa.md) را ببین.
