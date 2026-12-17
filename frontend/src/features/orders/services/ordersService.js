import {
  ensureAccessToken,
  refreshAccessToken,
} from '../../authentication/services/authService.js'
import { getTableSessionToken } from '../../customer/services/tableService.js'

const API_BASE_URL = (
  import.meta.env.VITE_API_BASE_URL ||
  'http://127.0.0.1:8000/api/v1'
).replace(/\/+$/, '')

async function apiRequest(path, { method = 'GET', body, headers = {} } = {}) {
  let token = await ensureAccessToken()

  const send = currentToken => fetch(`${API_BASE_URL}${path}`, {
    method,
    headers: {
      Accept: 'application/json',
      Authorization: `Bearer ${currentToken}`,
      ...headers,
      ...(body === undefined ? {} : { 'Content-Type': 'application/json' }),
    },
    body: body === undefined ? undefined : JSON.stringify(body),
  })

  let response = await send(token)
  if (response.status === 401) {
    token = await refreshAccessToken()
    response = await send(token)
  }

  const data = await response.json().catch(() => ({}))
  if (!response.ok) {
    const error = new Error(
      data.detail || 'درخواست با خطا مواجه شد. دوباره تلاش کن.',
    )
    error.status = response.status
    throw error
  }
  return data
}

export function createCheckout(items, idempotencyKey, customerNote = '') {
  const tableToken = getTableSessionToken()
  if (!tableToken) {
    const error = new Error('ابتدا باید میز را شناسایی کنی.')
    error.status = 401
    throw error
  }

  return apiRequest('/orders/checkout/', {
    method: 'POST',
    body: { items, customer_note: customerNote },
    headers: {
      'X-Table-Session': tableToken,
      'Idempotency-Key': idempotencyKey,
    },
  })
}

export function requestPayment(paymentId) {
  return apiRequest(`/payments/${paymentId}/request/`, { method: 'POST' })
}

export function getMyOrders() {
  return apiRequest('/orders/')
}

export function getOrder(orderId) {
  return apiRequest(`/orders/${orderId}/`)
}

export function getKitchenOrders() {
  return apiRequest('/orders/kitchen/')
}

export function getServiceReadyOrders() {
  return apiRequest('/orders/service/ready/')
}

export function deliverServiceOrder(orderId) {
  return apiRequest(`/orders/service/orders/${orderId}/deliver/`, {
    method: 'POST',
    body: {},
  })
}

export function updateKitchenItemStatus(itemId, nextStatus) {
  return apiRequest(`/orders/kitchen/items/${itemId}/status/`, {
    method: 'PATCH',
    body: { status: nextStatus },
  })
}
