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
