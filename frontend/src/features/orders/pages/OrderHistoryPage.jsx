import { useEffect, useState } from 'react'
import { Link } from 'react-router'

import { getMyOrders } from '../services/ordersService.js'
import { formatPrice } from '../../../shared/utils/formatPrice.js'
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

export default function OrderHistoryPage() {
  const [orders, setOrders] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    let active = true
    getMyOrders()
      .then(data => { if (active) setOrders(data) })
      .catch(err => { if (active) setError(err.status === 401 ? 'برای دیدن سفارش‌ها وارد شوید.' : err.message) })
      .finally(() => { if (active) setLoading(false) })
    return () => { active = false }
  }, [])

  return (
    <section className="workflow-page">
      <h1>سفارش‌های من</h1>
      {error && <Link className="workflow-link" to="/login?next=%2Forders">ورود</Link>}
      {loading && <p>در حال دریافت سفارش‌ها...</p>}
      {error && <p className="workflow-error" role="alert">{error}</p>}
      {!loading && !error && orders.length === 0 && (
        <p className="workflow-empty">هنوز سفارشی ثبت نکرده‌ای.</p>
      )}
      <div className="workflow-list">
        {orders.map(order => (
          <article className="workflow-item" key={order.id}>
            <div className="workflow-row">
              <strong>سفارش {String(order.id).slice(0, 8)}</strong>
              <span className="workflow-status">{STATUS_LABELS[order.status] || order.status}</span>
            </div>
            <div className="workflow-row">
              <span>میز {order.table_number}</span>
              <strong>{formatPrice(order.total)}</strong>
            </div>
            <Link to={`/orders/${order.id}`} className="workflow-link">مشاهده جزئیات</Link>
          </article>
        ))}
      </div>
    </section>
  )
}
