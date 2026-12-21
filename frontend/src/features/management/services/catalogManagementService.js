import { authenticatedFetch } from '../../authentication/services/authService.js'

function getErrorMessage(data, status) {
  if (data?.detail) return data.detail

  if (data && typeof data === 'object') {
    const messages = Object.entries(data)
      .map(([field, value]) => {
        const detail = Array.isArray(value) ? value.join('، ') : String(value)
        return `${field}: ${detail}`
      })
      .filter(Boolean)

    if (messages.length) return messages.join(' | ')
  }

  return `عملیات ناموفق بود. کد خطا: ${status}`
}

async function request(path, options = {}) {
  let response

  try {
    response = await authenticatedFetch(path, {
      ...options,
      headers: {
        Accept: 'application/json',
        ...options.headers,
      },
    })
  } catch (error) {
    if (error?.status) throw error
    throw new Error('ارتباط با سرور برقرار نشد. وضعیت Backend را بررسی کن.', { cause: error })
  }

  const data = await response.json().catch(() => ({}))

  if (!response.ok) {
    const error = new Error(getErrorMessage(data, response.status))
    error.status = response.status
    throw error
  }

  return data
}

function buildQuery(filters = {}) {
  const params = new URLSearchParams()

  if (filters.search?.trim()) params.set('search', filters.search.trim())
  if (filters.category_id) params.set('category_id', filters.category_id)
  if (filters.is_available !== undefined && filters.is_available !== '') {
    params.set('is_available', filters.is_available)
  }
  if (filters.is_active !== undefined && filters.is_active !== '') {
    params.set('is_active', filters.is_active)
  }

  const query = params.toString()
  return query ? `?${query}` : ''
}

export function getManagementMenuItems(filters) {
  return request(`/management/catalog/items/${buildQuery(filters)}`)
}

export function getManagementAddons(filters = {}) {
  return request(`/management/catalog/addons/${buildQuery(filters)}`)
}

export function createManagementAddon(payload) {
  return request('/management/catalog/addons/', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  })
}

export function updateManagementAddon(addonId, payload) {
  return request(`/management/catalog/addons/${encodeURIComponent(addonId)}/`, {
    method: 'PATCH',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  })
}

export function getManagementCategories(search = '') {
  return request(`/management/catalog/categories/${buildQuery({ search })}`)
}

export function createManagementMenuItem(formData) {
  return request('/management/catalog/items/', {
    method: 'POST',
    body: formData,
  })
}

export function updateManagementMenuItem(itemId, formData) {
  return request(`/management/catalog/items/${encodeURIComponent(itemId)}/`, {
    method: 'PATCH',
    body: formData,
  })
}

export function createManagementCategory(payload) {
  return request('/management/catalog/categories/', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  })
}

export function updateManagementCategory(categoryId, payload) {
  return request(`/management/catalog/categories/${encodeURIComponent(categoryId)}/`, {
    method: 'PATCH',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  })
}
