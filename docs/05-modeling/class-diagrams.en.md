# Class Diagrams — Implemented Core and Future Concepts

The diagrams are conceptual views. A class shown in a future-concept section is not proof of a Django model/table.

## Implemented core classes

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

## Future domain concepts (not current models)

`CancellationRequest`, `Refund`, separate staff `Role`/`Permission` entities, `OrderStatusHistory`, `OrderItemStatusHistory`, `Notification`, `NotificationAttempt`, and `NotificationTemplate` remain conceptual. Operational role choices are a field on `User`, not a separate model. `OTPChallenge` is stored in Redis, not PostgreSQL.

Use the Django model files and migrations as the actual schema authority.

## Management Application Classes (Future Design; Not Database Models)

The following diagram shows proposed application classes for the dashboard. `DashboardSummary` is a computed DTO, not a Django model; this design does not imply a new table or migration. The View and Permission classes are proposed runtime components and do not exist until implemented. `IsManager` is the shared permission for every management endpoint in the Management app and the owning Domains; the edge to the dashboard View is one representative use. The active-menu-item count also depends on the Category being active.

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

This diagram models only the central Dashboard classes; it is not an ERD or a complete class inventory for CRUD. `IsManager` must be reused by every management endpoint, including APIs in the owning Domains; its edge to `ManagementDashboardView` is shown only as a readable example. The `active_menu_item_count` uses the MenuItem-to-active-Category relationship. CRUD APIs for each area live in that Domain's management package, and the first-version Orders page is read-only. See [Management Class Design](management-class-design.en.md) for details.
