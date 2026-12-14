import { useCallback, useEffect, useState } from 'react'

import { formatPrice } from '../../../shared/utils/formatPrice.js'
import {
  completeKitchenOrder,
  getKitchenOrders,
  updateKitchenItemStatus,
} from '../services/ordersService.js'
import './workflow.css'

export default function KitchenOrdersPage() {
  const [orders, setOrders] = useState([])
  const [error, setError] = useState('')
  const [busyId, setBusyId] = useState('')

  const loadOrders = useCallback(async () => {
    try {
      const data = await getKitchenOrders()
      setOrders(data)
      setError('')
    } catch (err) {
      setError(err.status === 403
        ? 'این حساب اجازه دسترسی به آشپزخانه را ندارد. حساب کارکنان باید در Django Admin دارای is_staff باشد.'
        : err.message)
    }
  }, [])

  useEffect(() => {
    const initialLoadId = window.setTimeout(() => {
      void loadOrders()
    }, 0)
    const intervalId = window.setInterval(() => {
      void loadOrders()
    }, 5000)

    return () => {
      window.clearTimeout(initialLoadId)
      window.clearInterval(intervalId)
    }
  }, [loadOrders])

  async function advanceItem(item) {
    const next = item.status === 'QUEUED' ? 'IN_PREPARATION' : 'READY'
    setBusyId(item.id)
    try {
      await updateKitchenItemStatus(item.id, next)
      await loadOrders()
    } catch (err) {
      setError(err.message)
    } finally {
      setBusyId('')
    }
  }

  async function completeOrder(order) {
    setBusyId(order.id)
    try {
      await completeKitchenOrder(order.id)
      await loadOrders()
    } catch (err) {
      setError(err.message)
    } finally {
      setBusyId('')
    }
  }

  return (
    <section className="workflow-page">
      <div className="workflow-row">
        <h1>صف آشپزخانه</h1>
        <button className="workflow-button" onClick={loadOrders}>به‌روزرسانی</button>
      </div>
      <p className="workflow-muted">سفارش‌ها هر ۵ ثانیه به‌روزرسانی می‌شوند.</p>
      {error && <p className="workflow-error" role="alert">{error}</p>}
      {!error && orders.length === 0 && <p className="workflow-empty">در حال حاضر سفارش پرداخت‌شده‌ای در صف نیست.</p>}
      <div className="workflow-list">
        {orders.map(order => (
          <article className="workflow-item" key={order.id}>
            <div className="workflow-row">
              <strong>میز {order.table_number} · {String(order.id).slice(0, 8)}</strong>
              <strong>{formatPrice(order.total)}</strong>
            </div>
            {order.customer_note && <p>توضیحات: {order.customer_note}</p>}
            {order.items.map(item => (
              <div className="workflow-card" key={item.id}>
                <div className="workflow-row">
                  <strong>{item.food_name_snapshot} × {item.quantity}</strong>
                  <span className="workflow-status">{item.status}</span>
                </div>
                {item.addons?.map((addon, index) => (
                  <small key={`${item.id}-${index}`}>{addon.addon_name_snapshot} × {addon.quantity}</small>
                ))}
                {item.status !== 'READY' && (
                  <button
                    className="workflow-button workflow-button--primary"
                    disabled={Boolean(busyId)}
                    onClick={() => advanceItem(item)}
                  >
                    {busyId === item.id ? 'در حال ثبت...' : item.status === 'QUEUED' ? 'شروع آماده‌سازی' : 'آماده شد'}
                  </button>
                )}
              </div>
            ))}
            {order.status === 'READY' && (
              <button
                className="workflow-button workflow-button--primary"
                disabled={Boolean(busyId)}
                onClick={() => completeOrder(order)}
              >
                {busyId === order.id ? 'در حال ثبت...' : 'تحویل به مشتری و تکمیل سفارش'}
              </button>
            )}
          </article>
        ))}
      </div>
    </section>
  )
}
