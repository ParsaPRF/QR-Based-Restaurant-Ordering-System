# Catalog Domain Model: Ingredients and Add-ons

This document describes the ingredient composition of menu items and the optional add-ons customers may select during ordering. Both concepts belong to the `catalog` Django app, but they serve different product purposes.

## Conceptual distinction

- **Ingredient:** part of a food's composition, such as mushrooms, tomato, herbs, or bread. Ingredients describe the menu item; they are not customer selections.
- **Add-on:** an optional extra a customer may select for a menu item, such as extra plant-based cheese or avocado. Add-ons affect the order configuration and price.

An ingredient is not an add-on, and an add-on does not replace the ingredient list.

## Implemented models

### `Ingredient`

| Field | Type | Purpose |
|---|---|---|
| `id` | Primary key | Record identifier |
| `name` | `CharField(100)` | Ingredient name |
| `slug` | unique `SlugField(120)` | Stable text identifier |
| `description` | `TextField` | Optional description |
| `image` | nullable `ImageField` | Optional image stored under `ingredients/` |
| `is_active` | Boolean | Controls whether the ingredient is exposed in public catalog responses |
| `created_at`, `updated_at` | DateTime | Creation and last-update timestamps |

Deactivating an ingredient hides it from public menu responses. The record and its menu-item associations remain stored.

### `MenuItemIngredient`

This through model associates `MenuItem` and `Ingredient`, and stores attributes specific to the composition of that menu item.

| Field | Type | Purpose |
|---|---|---|
| `menu_item` | ForeignKey | Related menu item; deleting the menu item cascades to the association |
| `ingredient` | ForeignKey | Related ingredient; deletion is protected while referenced |
| `quantity` | `Decimal(10,2)` | Positive ingredient quantity for this menu item |
| `unit` | `CharField(8)` | Measurement unit |
| `is_optional` | Boolean | Indicates an optional ingredient in the displayed composition |
| `sort_order` | PositiveInteger | Display order |

Supported units are `g`, `kg`, `ml`, `l`, `pcs`, and `tbsp`. A database uniqueness constraint allows one association per menu-item/ingredient pair, and quantity must be greater than zero.

### `Addon`

A reusable record representing an optional extra customers may select.

| Field | Type | Purpose |
|---|---|---|
| `id` | Primary key | Record identifier |
| `name` | `CharField(100)` | Add-on name |
| `description` | `TextField` | Optional description |
| `is_active` | Boolean | Global active state |
| `created_at`, `updated_at` | DateTime | Creation and last-update timestamps |

### `MenuItemAddon`

This through model associates a menu item with a selectable add-on. Price and availability are stored on the association, so one add-on may have a different price or availability for different menu items.

| Field | Type | Purpose |
|---|---|---|
| `menu_item` | ForeignKey | Related menu item |
| `addon` | ForeignKey | Reusable add-on |
| `price` | `Decimal(12,0)` | Price for this menu item, in Toman |
| `is_available` | Boolean | Availability for this menu item |
| `sort_order` | PositiveInteger | Display order |
| `created_at`, `updated_at` | DateTime | Creation and last-update timestamps |

The menu-item/add-on pair is unique and the price cannot be negative.

## Relationships

```text
MenuItem 1 ─── * MenuItemIngredient * ─── 1 Ingredient
MenuItem 1 ─── * MenuItemAddon      * ─── 1 Addon
```

The two association models intentionally store different information: quantity/unit/optionality for ingredients, and price/availability for add-ons.

## Public API representation

The API base path is `/api/v1/`.

### `GET /catalog/menu/`

Returns active categories and available menu items. Each menu item includes its active `ingredients` and currently selectable `addons`.

### `GET /catalog/items/{id}/`

Returns one available menu item with active ingredient details and permitted add-ons.

Each `ingredients` entry contains `id`, `name`, `slug`, `description`, `image_url`, `quantity`, `unit`, and `is_optional`. Each `addons` entry contains `id`, `name`, `price`, and `is_available`.

### Public filtering rules

- Unavailable menu items and items under inactive categories are not returned in the public menu.
- An add-on is returned only when `MenuItemAddon.is_available=True` and `Addon.is_active=True`.
- An ingredient is returned only when `Ingredient.is_active=True`.
- No public CRUD endpoint exists for ingredients or add-ons; administration is performed through Django Admin.

## Order snapshots and customer UI

Selected add-ons are persisted through the order models. Add-on name and price are snapshotted so later catalog changes do not rewrite historical orders. Ingredients describe menu composition and are displayed on the customer-facing menu-item details page; they are not persisted as customer-selected order options.

The React `MenuItemDetailsPage` renders `IngredientAccordion` using the ingredient data returned by the item-detail API.
