import { useCallback, useEffect, useState } from 'react'
import { Link, useParams } from 'react-router'

import { formatPrice } from '../../../shared/utils/formatPrice.js'
import {
  getOrder,
  requestPayment,
} from '../services/ordersService.js'
import './workflow.css'

const STATUS_LABELS = {
  PENDING_PAYMENT: 'در انتظار پرداخت',
  QUEUED: 'در صف آشپزخانه',
  IN_PREPARATION: 'در حال آماده‌سازی',
  READY: 'آماده تحویل',
  COMPLETED: 'تحویل‌شده',
  CANCELLATION_REQUESTED: 'درخواست لغو',
  CANCELLED: 'لغوشده',
  EXPIRED: 'منقضی‌شده',
}

const ITEM_STATUS_LABELS = {
  QUEUED: 'در صف آماده‌سازی',
  IN_PREPARATION: 'در حال آماده‌سازی',
  READY: 'آماده',
}

export default function OrderDetailPage() {
  const { orderId } = useParams()
  const [order, setOrder] = useState(null)
  const [error, setError] = useState('')
  const [paying, setPaying] = useState(false)

  const loadOrder = useCallback(async () => {
    try {
      const data = await getOrder(orderId)
      setOrder(data)
      setError('')
    } catch (err) {
      setError(err.message)
    }
  }, [orderId])

  useEffect(() => {
    const initialLoadId = window.setTimeout(() => {
      void loadOrder()
    }, 0)
    const intervalId = window.setInterval(() => {
      void loadOrder()
    }, 5000)

    return () => {
      window.clearTimeout(initialLoadId)
      window.clearInterval(intervalId)
    }
  }, [loadOrder])

  async function handleRetryPayment() {
    if (!order?.payment_id || paying) return
    setPaying(true)
    setError('')
    try {
      const result = await requestPayment(order.payment_id)
      window.location.assign(result.payment_url)
    } catch (err) {
      setError(err.message)
    } finally {
      setPaying(false)
    }
  }

  if (error && !order) {
    return <section className="workflow-page"><p className="workflow-error">{error}</p><Link to="/orders">بازگشت به سفارش‌ها</Link></section>
  }
  if (!order) return <p>در حال دریافت جزئیات سفارش...</p>

  return (
    <section className="workflow-page">
      <div className="workflow-row">
        <h1>جزئیات سفارش</h1>
        <span className="workflow-status">{STATUS_LABELS[order.status] || order.status}</span>
      </div>
      <div className="workflow-card">
        <div className="workflow-row"><span>شماره سفارش</span><strong dir="ltr">{String(order.id).slice(0, 12)}</strong></div>
        <div className="workflow-row"><span>میز</span><strong>{order.table_number}</strong></div>
        <div className="workflow-row"><span>وضعیت پرداخت</span><strong>{order.payment_status}</strong></div>
        <div className="workflow-row"><span>مبلغ کل</span><strong>{formatPrice(order.total)}</strong></div>
      </div>
      <h2>اقلام سفارش</h2>
      <div className="workflow-list">
        {order.items.map(item => (
          <article className="workflow-item" key={item.id}>
            <div className="workflow-row">
              <strong>{item.food_name_snapshot} × {item.quantity}</strong>
              <span className="workflow-status">{ITEM_STATUS_LABELS[item.status] || item.status}</span>
            </div>
            <strong>{formatPrice(item.line_total + (item.addons || []).reduce((sum, addon) => sum + Number(addon.line_total), 0))}</strong>
            {item.addons?.length > 0 && (
              <ul>{item.addons.map((addon, index) => <li key={`${item.id}-${index}`}>{addon.addon_name_snapshot} × {addon.quantity}</li>)}</ul>
            )}
          </article>
        ))}
      </div>
      {order.customer_note && <p>توضیحات: {order.customer_note}</p>}
      {import.meta.env.VITE_TERMINAL_DEMO === 'true' ? (
        <p>سفارش آزمایشی است. پرداخت و ارسال به آشپزخانه فعال نیست.</p>
      ) : order.payment_status !== 'SUCCESS' && ['PENDING_PAYMENT', 'FAILED', 'UNKNOWN'].includes(order.status) && (
        <button className="workflow-button workflow-button--primary" disabled={paying} onClick={handleRetryPayment}>
          {paying ? 'در حال انتقال...' : 'تلاش دوباره برای پرداخت'}
        </button>
      )}
      {error && <p className="workflow-error" role="alert">{error}</p>}
      <Link to="/orders" className="workflow-link">بازگشت به سفارش‌ها</Link>
    </section>
  )
}
