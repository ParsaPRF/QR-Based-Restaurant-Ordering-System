# Catalog Class Design — Current Implementation

The current code names are `MenuItem` and `MenuItemAddon`; older conceptual documents may use `Food` and `FoodAddOn` for the same concepts.

## `Category`

Stores name, unique slug, icon key, active state and sort order. Public menu returns active categories.

## `Addon`

Stores add-on name, description and active state.

## `MenuItem`

Stores Category FK, name, description, whole-Toman Decimal price, optional uploaded image, availability flag and sort order. Public menu hides unavailable items and items under inactive categories.

## `MenuItemAddon`

Through model for MenuItem/Addon many-to-many. Stores association-specific price, availability and sort order. The pair (`menu_item`, `addon`) is unique.

## Admin and API

Catalog data is managed through Django Admin. Public API routes are `GET /api/v1/catalog/menu/` and `GET /api/v1/catalog/items/{id}/`. The React menu reads category/item data from the API; food images are served through Django media/Nginx.

## Rules

- Add-ons are optional in the current MVP.
- Add-on quantity may be greater than one; no maximum quantity limit is currently configured.
- Checkout revalidates MenuItem and MenuItemAddon availability and reads prices from the database.
- OrderItem and OrderItemAddon preserve historical name/price snapshots.
