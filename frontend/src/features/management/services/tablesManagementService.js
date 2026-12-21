import { authenticatedFetch } from '../../authentication/services/authService.js'

const TABLES_PATH = '/management/tables/'

function getErrorMessage(data, fallback) {
  if (typeof data?.detail === 'string') return data.detail

  if (data && typeof data === 'object') {
    const messages = Object.entries(data)
      .flatMap(([field, value]) => {
        const values = Array.isArray(value) ? value : [value]
        return values
          .filter(item => typeof item === 'string')
          .map(item => `${field}: ${item}`)
      })

    if (messages.length) return messages.join(' | ')
  }

  return fallback
}

async function tableRequest(path, options = {}) {
  let response

  try {
    response = await authenticatedFetch(path, {
      ...options,
      headers: {
        Accept: 'application/json',
        ...options.headers,
      },
    })
  } catch (cause) {
    if (cause?.status) throw cause
    throw new Error('ارتباط با سرور برقرار نشد. وضعیت Backend را بررسی کن.', { cause })
  }

  const data = await response.json().catch(() => ({}))

  if (!response.ok) {
    const error = new Error(
      getErrorMessage(data, `عملیات میزها ناموفق بود. کد خطا: ${response.status}`),
    )
    error.status = response.status
    error.data = data
    throw error
  }

  return data
}

function jsonOptions(method, payload) {
  return {
    method,
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  }
}

export async function getManagementTables({
  search = '',
  isActive = '',
  page = 1,
  pageSize = 12,
} = {}) {
  const params = new URLSearchParams()
  if (search.trim()) params.set('search', search.trim())
  if (isActive !== '') params.set('is_active', isActive)
  params.set('page', String(page))
  params.set('page_size', String(pageSize))
  return tableRequest(`${TABLES_PATH}?${params.toString()}`)
}

export function createManagementTable(payload) {
  return tableRequest(TABLES_PATH, jsonOptions('POST', payload))
}

export function updateManagementTable(tableId, payload) {
  return tableRequest(
    `${TABLES_PATH}${encodeURIComponent(tableId)}/`,
    jsonOptions('PATCH', payload),
  )
}

export function activateManagementTable(tableId) {
  return tableRequest(`${TABLES_PATH}${encodeURIComponent(tableId)}/activate/`, { method: 'POST' })
}

export function deactivateManagementTable(tableId) {
  return tableRequest(`${TABLES_PATH}${encodeURIComponent(tableId)}/deactivate/`, { method: 'POST' })
}

export function rotateManagementTableQr(tableId) {
  return tableRequest(`${TABLES_PATH}${encodeURIComponent(tableId)}/qr/rotate/`, { method: 'POST' })
}

export function revokeManagementTableQr(tableId) {
  return tableRequest(`${TABLES_PATH}${encodeURIComponent(tableId)}/qr/revoke/`, { method: 'POST' })
}

export function revokeAllManagementTableQrs() {
  return tableRequest(`${TABLES_PATH}qr/revoke-all/`, { method: 'POST' })
}

export function resetManagementTableAccessCode(tableId, accessCode) {
  return tableRequest(
    `${TABLES_PATH}${encodeURIComponent(tableId)}/access-code/`,
    jsonOptions('POST', { access_code: accessCode }),
  )
}
