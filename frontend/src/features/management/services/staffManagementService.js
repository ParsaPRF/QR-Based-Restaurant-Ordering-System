import { authenticatedFetch } from '../../authentication/services/authService.js'


const STAFF_PATH = '/management/staff/'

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

async function staffRequest(path, options = {}) {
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
    throw new Error('ارتباط با سرور برقرار نشد. وضعیت Backend را بررسی کن.', {
      cause,
    })
  }

  const data = await response.json().catch(() => ({}))

  if (!response.ok) {
    const error = new Error(
      getErrorMessage(data, `عملیات کارکنان ناموفق بود. کد خطا: ${response.status}`),
    )
    error.status = response.status
    error.data = data
    throw error
  }

  return data
}

export async function getManagementStaff({
  search = '',
  staffRole = '',
  isActive = '',
  page = 1,
  pageSize = 10,
} = {}) {
  const params = new URLSearchParams()

  if (search.trim()) params.set('search', search.trim())
  if (staffRole) params.set('staff_role', staffRole)
  if (isActive !== '') params.set('is_active', isActive)
  params.set('page', String(page))
  params.set('page_size', String(pageSize))

  return staffRequest(`${STAFF_PATH}?${params.toString()}`)
}

export async function createManagementStaff(payload) {
  return staffRequest(STAFF_PATH, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  })
}

export async function updateManagementStaff(userId, payload) {
  return staffRequest(`${STAFF_PATH}${encodeURIComponent(userId)}/`, {
    method: 'PATCH',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  })
}
