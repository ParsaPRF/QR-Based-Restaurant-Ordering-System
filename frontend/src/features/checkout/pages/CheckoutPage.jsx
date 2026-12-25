import { useState } from 'react'
import { Link, useNavigate } from 'react-router'

import { useCart } from '../../cart/context/useCart.js'
import { formatPrice } from '../../../shared/utils/formatPrice.js'
import { getTableSessionToken } from '../../customer/services/tableService.js'
import {
  createCheckout,
  requestPayment,
} from '../../orders/services/ordersService.js'
import '../../orders/pages/workflow.css'

const terminalDemo = import.meta.env.VITE_TERMINAL_DEMO === 'true'
const CHECKOUT_KEY = 'qr-restaurant-checkout-idempotency-key'
const PENDING_PAYMENT_KEY = 'qr-restaurant-pending-payment-id'

function getCheckoutKey() {
  try {
    const existingKey = window.sessionStorage.getItem(CHECKOUT_KEY)
    if (existingKey) {
      return existingKey
    }

    const newKey = globalThis.crypto?.randomUUID?.() || `${Date.now()}-${Math.random()}`
    window.sessionStorage.setItem(CHECKOUT_KEY, newKey)
    return newKey
  } catch {
    return globalThis.crypto?.randomUUID?.() || `${Date.now()}-${Math.random()}`
  }
}

export default function CheckoutPage() {
  const navigate = useNavigate()
  const { items, clearCart } = useCart()
  const [customerNote, setCustomerNote] = useState('')
  const [pendingPaymentId, setPendingPaymentId] = useState(() => {
    try {
      if (terminalDemo) return ''
      return window.sessionStorage.getItem(PENDING_PAYMENT_KEY) || ''
    } catch {
      return ''
    }
  })
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const estimatedTotal = items.reduce((total, item) => {
    const addonTotal = (item.addons || []).reduce(
      (sum, addon) => sum + Number(addon.unitPrice) * Number(addon.quantity),
      0,
    )
    return total + (Number(item.unitPrice) + addonTotal) * Number(item.quantity)
  }, 0)

  async function handlePayment() {
    if (loading) return
    if (!items.length && !pendingPaymentId) {
      setError('سبد خرید خالی است.')
      return
    }
    if (!getTableSessionToken()) {
      navigate('/table')
      return
    }

    setError('')
    setLoading(true)
    try {
      let paymentId = pendingPaymentId

      if (!paymentId) {
        const payloadItems = items.map(item => ({
          menu_item_id: Number(item.menuItemId),
          quantity: Number(item.quantity),
          addons: (item.addons || []).map(addon => ({
            addon_id: Number(addon.addonId),
            quantity: Number(addon.quantity),
          })),
        }))

        const checkout = await createCheckout(
          payloadItems,
          getCheckoutKey(),
          customerNote,
        )
        if (terminalDemo) {
          window.sessionStorage.removeItem(CHECKOUT_KEY)
          clearCart()
          navigate(`/orders/${checkout.order.id}`, { replace: true })
          return
        }
        paymentId = checkout.payment.id
        setPendingPaymentId(paymentId)
        try {
          window.sessionStorage.removeItem(CHECKOUT_KEY)
          window.sessionStorage.setItem(PENDING_PAYMENT_KEY, paymentId)
        } catch {
          // The payment ID remains available in component state.
        }
      }

      const result = await requestPayment(paymentId)
      clearCart()
      try {
        window.sessionStorage.removeItem(PENDING_PAYMENT_KEY)
      } catch {
        // Navigation can continue without session storage.
      }
      window.location.assign(result.payment_url)
    } catch (requestError) {
      if (requestError.status === 401) {
        navigate('/login?next=%2Fcheckout')
        return
      }
      setError(requestError.message)
    } finally {
      setLoading(false)
    }
  }

  return (
    <section className="workflow-page">
      <h1>تکمیل سفارش</h1>
      <p className="workflow-muted">
        {terminalDemo ? 'سفارش آزمایشی در وضعیت انتظار پرداخت ذخیره می‌شود. مبلغی دریافت نمی‌شود و سفارش به آشپزخانه نمی‌رود.' : 'مبلغ نهایی در سرور دوباره محاسبه می‌شود. پرداخت از طریق محیط آزمایشی زرین‌پال انجام خواهد شد.'}
      </p>

      {pendingPaymentId ? (
        <div className="workflow-card">
          <strong>یک پرداخت ناتمام برای این سفارش وجود دارد.</strong>
          <p>برای ادامه، همان پرداخت را دوباره باز کن.</p>
        </div>
      ) : (
        <>
          <div className="workflow-card">
            {items.map(item => (
              <div className="workflow-row" key={item.lineId}>
                <span>{item.name} × {item.quantity}</span>
                <strong>{formatPrice((Number(item.unitPrice) + (item.addons || []).reduce((sum, addon) => sum + Number(addon.unitPrice) * Number(addon.quantity), 0)) * Number(item.quantity))}</strong>
              </div>
            ))}
            <div className="workflow-total">
              <span>جمع تخمینی</span>
              <strong>{formatPrice(estimatedTotal)}</strong>
            </div>
          </div>
          <label className="workflow-field">
            توضیحات سفارش (اختیاری)
            <textarea
              rows="3"
              maxLength={2000}
              value={customerNote}
              onChange={event => setCustomerNote(event.target.value)}
              placeholder="مثلاً بدون سس یا کم‌نمک"
            />
          </label>
        </>
      )}

      {error && <p className="workflow-error" role="alert">{error}</p>}

      <button
        type="button"
        className="workflow-button workflow-button--primary"
        disabled={loading || (!items.length && !pendingPaymentId)}
        onClick={handlePayment}
      >
        {loading ? 'در حال ثبت...' : terminalDemo ? 'ثبت سفارش آزمایشی' : 'ثبت سفارش و پرداخت'}
      </button>
      <Link to="/cart" className="workflow-link">بازگشت به سبد خرید</Link>
    </section>
  )
}
