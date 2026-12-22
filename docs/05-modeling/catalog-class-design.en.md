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

## `Ingredient`

Ingredients are independent records that can be reused by multiple menu items. Each ingredient stores a name, unique slug, description, optional image, active state, and creation/update timestamps.

## `MenuItemIngredient`

Through model for the many-to-many relationship between `MenuItem` and `Ingredient`. It stores how an ingredient is used in a particular menu item:

- `quantity`: Decimal amount greater than zero.
- `unit`: one of `g`, `kg`, `ml`, `l`, `pcs`, or `tbsp`.
- `is_optional`: indicates whether the ingredient is optional for that menu item.
- `sort_order`: ingredient display order.

The (`menu_item`, `ingredient`) pair is unique. Deleting a menu item removes its ingredient links. An ingredient that is in use cannot be deleted because the relationship uses `PROTECT`.

## Ingredient versus Addon

`Ingredient` and `Addon` represent separate concepts:

- `Ingredient` describes the composition of a menu item.
- `Addon` is an optional customer-selectable choice and may have an association-specific price.

These models are not interchangeable.

## Admin and API

The current React Management portal supports category/menu-item CRUD and AddOn CRUD. AddOns are managed at `/api/v1/management/catalog/addons/`; per-menu-item price and availability are configured through the `addon_links` input and stored on `MenuItemAddon`. Ingredient CRUD is not available in the React Management UI yet; ingredients and their menu-item associations are currently managed through Django Admin.

The public API routes are `GET /api/v1/catalog/menu/` and `GET /api/v1/catalog/items/{id}/`. Both responses include menu-item ingredients in the `ingredients` field. Each ingredient row contains its ID, name, slug, description, image URL, quantity, unit, and optionality. Inactive ingredients are excluded from public responses.

The React menu reads category, item, add-on, and ingredient data from the API; images are served through Django media/Nginx. Customer-facing rendering of ingredient details is implemented in the current Frontend.

## Rules

- Add-ons are optional in the current MVP.
- Add-on quantity may be greater than one; no maximum quantity limit is currently configured.
- Checkout revalidates MenuItem and MenuItemAddon availability and reads prices from the database.
- OrderItem and OrderItemAddon preserve historical name/price snapshots.
