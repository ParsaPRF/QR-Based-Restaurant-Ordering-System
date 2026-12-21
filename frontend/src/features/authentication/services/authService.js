const API_BASE_URL = (
  import.meta.env.VITE_API_BASE_URL ||
  '/api/v1'
).replace(/\/+$/, '')

let accessToken = null
let refreshPromise = null

function normalizeDigits(value) {
  return value
    .replace(/[۰-۹]/g, d => String(d.charCodeAt(0) - 1776))
    .replace(/[٠-٩]/g, d => String(d.charCodeAt(0) - 1632))
}

export function normalizePhoneNumber(value) {
  let phone = normalizeDigits(value).trim().replace(/[\s()-]/g, '')

  if (/^09\d{9}$/.test(phone)) {
    phone = `+98${phone.slice(1)}`
  } else if (/^989\d{9}$/.test(phone)) {
    phone = `+${phone}`
  }

  if (!/^\+[1-9]\d{1,14}$/.test(phone)) {
    throw new Error('شماره موبایل معتبر نیست.')
  }

  return phone
}

async function getCsrfToken() {
  const response = await fetch(`${API_BASE_URL}/customer-auth/csrf/`, {
    credentials: 'include',
  })

  if (!response.ok) {
    const error = new Error('دریافت CSRF Token ناموفق بود.')
    error.status = response.status
    throw error
  }

  const data = await response.json()
  return data.csrfToken
}

async function postAuth(path, body) {
  const csrfToken = await getCsrfToken()

  const response = await fetch(`${API_BASE_URL}${path}`, {
    method: 'POST',
    credentials: 'include',
    headers: {
      'Content-Type': 'application/json',
      'X-CSRFToken': csrfToken,
    },
    body: JSON.stringify(body),
  })

  const data = await response.json().catch(() => ({}))

  if (!response.ok) {
    let message = data.detail || 'عملیات ناموفق بود.'
    if (response.status === 429) {
      message = `محدودیت درخواست فعال است. ${response.headers.get('Retry-After') || ''} ثانیه دیگر تلاش کن.`
    } else if (response.status === 503) {
      message = 'سرویس احراز هویت موقتاً در دسترس نیست.'
    } else if (response.status === 400) {
      message = 'اطلاعات واردشده نامعتبر است یا کد OTP منقضی شده.'
    }
    const error = new Error(message)
    error.status = response.status
    throw error
  }

  return data
}

export async function requestOtp(phone) {
  const phoneNumber = normalizePhoneNumber(phone)
  await postAuth('/customer-auth/otp/request/', { phone_number: phoneNumber })
  return phoneNumber
}

export async function verifyOtp(phone, otp) {
  const phoneNumber = normalizePhoneNumber(phone)
  const code = normalizeDigits(otp).trim()

  if (!/^\d{6}$/.test(code)) {
    throw new Error('کد تأیید باید شش رقم باشد.')
  }

  const data = await postAuth('/customer-auth/otp/verify/', {
    phone_number: phoneNumber,
    otp: code,
  })

  if (!data.access) {
    throw new Error('Access Token دریافت نشد.')
  }

  accessToken = data.access
  return accessToken
}

export function getAccessToken() {
  return accessToken
}

export async function refreshAccessToken() {
  if (refreshPromise) {
    return refreshPromise
  }

  refreshPromise = (async () => {
    const data = await postAuth('/customer-auth/token/refresh/', {})
    if (!data.access) {
      const error = new Error('نشست ورود منقضی شده است. دوباره وارد شو.')
      error.status = 401
      throw error
    }
    accessToken = data.access
    return accessToken
  })().finally(() => {
    refreshPromise = null
  })

  return refreshPromise
}

export async function ensureAccessToken() {
  return accessToken || refreshAccessToken()
}

export async function authenticatedFetch(path, options = {}) {
  let token = await ensureAccessToken()

  const send = currentToken => fetch(`${API_BASE_URL}${path}`, {
    ...options,
    headers: {
      Accept: 'application/json',
      ...options.headers,
      Authorization: `Bearer ${currentToken}`,
    },
  })

  let response = await send(token)

  if (response.status === 401) {
    token = await refreshAccessToken()
    response = await send(token)
  }

  return response
}

export async function getStaffProfile() {
  const response = await authenticatedFetch('/customer-auth/staff/me/')
  const data = await response.json().catch(() => ({}))

  if (!response.ok) {
    const error = new Error(
      data.detail || 'دسترسی کارکنان تأیید نشد.',
    )
    error.status = response.status
    throw error
  }

  return data
}

export async function attachCustomerToTableSession() {
  const { getTableSessionToken } = await import(
    '../../customer/services/tableService.js'
  )

  const tableToken = getTableSessionToken()
  if (!tableToken || !accessToken) {
    throw new Error('اطلاعات احراز هویت یا نشست میز موجود نیست.')
  }

  const response = await fetch(
    `${API_BASE_URL}/tables/sessions/current/attach-customer/`,
    {
      method: 'POST',
      headers: {
        Authorization: `Bearer ${accessToken}`,
        'X-Table-Session': tableToken,
      },
    },
  )

  if (!response.ok) {
    throw new Error('اتصال مشتری به نشست میز ناموفق بود.')
  }

  return response.json()
}
