export function normalizeAddon(addon) {
  return {
    id: String(addon.id),
    name: addon.name,
    price: Number(addon.price),
    isAvailable: addon.is_available === true,
  }
}

export function normalizeIngredient(ingredient) {
  return {
    id: String(ingredient.id),
    name: ingredient.name,
    slug: ingredient.slug,
    description: ingredient.description || '',
    imageUrl: ingredient.image_url || null,
    quantity: Number(ingredient.quantity),
    unit: ingredient.unit,
    isOptional: ingredient.is_optional === true,
  }
}

export function normalizeMenuItem(item) {
  return {
    id: String(item.id),
    name: item.name,
    description: item.description || '',
    categoryId: String(item.category_id),
    price: Number(item.price),
    imageUrl: item.image_url || null,
    isAvailable: item.is_available === true,

    addons: Array.isArray(item.addons)
      ? item.addons.map(normalizeAddon)
      : [],

    ingredients: Array.isArray(item.ingredients)
      ? item.ingredients.map(normalizeIngredient)
      : [],
  }
}

export function normalizeMenuResponse(response) {
  const categories = Array.isArray(response?.categories)
    ? response.categories
    : []

  const items = Array.isArray(response?.items)
    ? response.items
    : []

  return {
    categories: categories
      .filter((category) => category.is_active !== false)
      .map((category) => ({
        id: String(category.id),
        name: category.name,
        slug: category.slug,
        iconKey: category.icon || 'utensils',
      })),

    items: items.map(normalizeMenuItem),
  }
}
