const API_BASE_URL = (
  import.meta.env.VITE_API_BASE_URL ||
  'http://127.0.0.1:8000/api/v1'
).replace(/\/+$/, '')

const SESSION_STORAGE_KEY = 'qr-restaurant-table-session'

let inMemoryToken = null
const pendingQrResolutions = new Map()

export class TableApiError extends Error {
  constructor(message, status = 0, retryAfter = null) {
    super(message)
    this.name = 'TableApiError'
    this.status = status
    this.retryAfter = retryAfter
  }
}

function getApiErrorMessage(status, retryAfter) {
  switch (status) {
    case 400:
      return 'شماره میز یا کد دسترسی نادرست است.'
    case 401:
      return 'نشست میز معتبر نیست. لطفاً میز را دوباره شناسایی کن.'
    case 404:
      return 'کد QR معتبر نیست یا پیدا نشد.'
    case 409:
      return 'این میز در حال حاضر قابل استفاده نیست.'
    case 429:
      return retryAfter
        ? `تعداد تلاش‌ها بیش از حد مجاز است. ${retryAfter} ثانیه دیگر تلاش کن.`
        : 'تعداد تلاش‌ها بیش از حد مجاز است. کمی بعد دوباره تلاش کن.'
    case 503:
      return 'سرویس شناسایی میز موقتاً در دسترس نیست.'
    default:
      return 'در ارتباط با سرور خطایی رخ داد. دوباره تلاش کن.'
  }
}

async function request(
  path,
  { method = 'GET', body, requiresSession = false } = {},
) {
  const headers = {
    Accept: 'application/json',
  }

  if (body !== undefined) {
    headers['Content-Type'] = 'application/json'
  }

  if (requiresSession) {
    const token = getTableSessionToken()

    if (!token) {
      throw new TableApiError(
        'ابتدا باید میز را شناسایی کنی.',
        401,
      )
    }

    headers['X-Table-Session'] = token
  }

  let response

  try {
    response = await fetch(`${API_BASE_URL}${path}`, {
      method,
      headers,
      body: body === undefined ? undefined : JSON.stringify(body),
    })
  } catch {
    throw new TableApiError(
      'ارتباط با سرور برقرار نشد. وضعیت Backend را بررسی کن.',
    )
  }

  if (response.status === 204) {
    if (!response.ok) {
      throw new TableApiError(getApiErrorMessage(response.status))
    }

    return null
  }

  if (!response.ok) {
    const retryAfter = response.headers.get('Retry-After')

    throw new TableApiError(
      getApiErrorMessage(response.status, retryAfter),
      response.status,
      retryAfter,
    )
  }

  return response.json()
}

function saveSession(response) {
  const token = response?.table_session_token

  if (typeof token !== 'string' || !token) {
    throw new TableApiError(
      'پاسخ سرور فاقد اطلاعات معتبر نشست میز است.',
    )
  }

  inMemoryToken = token

  try {
    window.sessionStorage.setItem(SESSION_STORAGE_KEY, token)
  } catch {
    // Keep the session available in memory when storage is unavailable.
  }

  return response
}

export function getTableSessionToken() {
  try {
    return window.sessionStorage.getItem(SESSION_STORAGE_KEY) || inMemoryToken
  } catch {
    return inMemoryToken
  }
}

export function clearTableSession() {
  inMemoryToken = null

  try {
    window.sessionStorage.removeItem(SESSION_STORAGE_KEY)
  } catch {
    // The in-memory session is still cleared.
  }
}

export function normalizeDigits(value) {
  return value
    .replace(/[۰-۹]/g, (digit) =>
      String(digit.charCodeAt(0) - 1776),
    )
    .replace(/[٠-٩]/g, (digit) =>
      String(digit.charCodeAt(0) - 1632),
    )
}

export async function verifyManualTable(tableNumber, accessCode) {
  const response = await request('/tables/manual/verify/', {
    method: 'POST',
    body: {
      table_number: tableNumber,
      access_code: accessCode,
    },
  })

  return saveSession(response)
}

export function resolveQrTable(token) {
  const existingRequest = pendingQrResolutions.get(token)

  if (existingRequest) {
    return existingRequest
  }

  const pendingRequest = request('/tables/qr/resolve/', {
    method: 'POST',
    body: { token },
  })
    .then(saveSession)
    .finally(() => {
      pendingQrResolutions.delete(token)
    })

  pendingQrResolutions.set(token, pendingRequest)

  return pendingRequest
}

export function getCurrentTableSession() {
  return request('/tables/sessions/current/', {
    requiresSession: true,
  })
}

export async function endCurrentTableSession() {
  try {
    await request('/tables/sessions/current/', {
      method: 'DELETE',
      requiresSession: true,
    })
  } finally {
    clearTableSession()
  }
}