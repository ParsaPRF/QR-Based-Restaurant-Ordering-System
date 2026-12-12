import {
  normalizeMenuItem,
  normalizeMenuResponse,
} from '../utils/normalizeMenuResponse.js'

const API_BASE_URL = (
  import.meta.env.VITE_API_BASE_URL ||
  'http://127.0.0.1:8000/api/v1'
).replace(/\/+$/, '')

async function fetchJson(path, { notFoundAsNull = false } = {}) {
  let response

  try {
    response = await fetch(`${API_BASE_URL}${path}`, {
      headers: {
        Accept: 'application/json',
      },
    })
  } catch {
    throw new Error(
      'ارتباط با سرور برقرار نشد. وضعیت Backend را بررسی کن.',
    )
  }

  if (notFoundAsNull && response.status === 404) {
    return null
  }

  if (!response.ok) {
    throw new Error(
      `دریافت اطلاعات از سرور ناموفق بود. کد خطا: ${response.status}`,
    )
  }

  return response.json()
}

export async function getPublicMenu() {
  const response = await fetchJson('/catalog/menu/')

  return normalizeMenuResponse(response)
}

export async function getMenuItemById(itemId) {
  const response = await fetchJson(
    `/catalog/items/${encodeURIComponent(itemId)}/`,
    { notFoundAsNull: true },
  )

  return response ? normalizeMenuItem(response) : null
}