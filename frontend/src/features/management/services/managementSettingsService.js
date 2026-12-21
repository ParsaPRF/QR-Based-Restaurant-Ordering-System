import { authenticatedFetch } from '../../authentication/services/authService.js'

const ENDPOINT = '/management/settings/'

function getErrorMessage(data, status) {
  if (data?.detail) return data.detail

  if (data && typeof data === 'object') {
    const messages = Object.entries(data)
      .map(([field, value]) => {
        const detail = Array.isArray(value)
          ? value.map(item => item?.string || String(item)).join('، ')
          : String(value)
        return `${field}: ${detail}`
      })
      .filter(Boolean)

    if (messages.length) return messages.join(' | ')
  }

  return `عملیات ناموفق بود. کد خطا: ${status}`
}

async function request(options = {}) {
  let response

  try {
    response = await authenticatedFetch(ENDPOINT, {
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

export function getManagementSettings() {
  return request()
}

export function updateManagementSettings(formData) {
  return request({
    method: 'PATCH',
    body: formData,
  })
}
