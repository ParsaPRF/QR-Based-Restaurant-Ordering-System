export function normalizeAddon(addon) {
  return {
    id: String(addon.id),
    name: addon.name,
    price: Number(addon.price),
    isAvailable: addon.is_available === true,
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