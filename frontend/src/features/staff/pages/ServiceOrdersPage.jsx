import { useCallback, useEffect, useMemo, useState } from 'react'

import { formatPrice } from '../../../shared/utils/formatPrice.js'
import {
  deliverServiceOrder,
  getServiceReadyOrders,
} from '../../orders/services/ordersService.js'
import '../../orders/pages/workflow.css'
import './service.css'

const PERSIAN_DIGITS = '۰۱۲۳۴۵۶۷۸۹'

function toPersianDigits(value) {
  return String(value).replace(
    /\d/g,
    digit => PERSIAN_DIGITS[Number(digit)],
  )
}

function formatElapsed(readyAt, now) {
  const timestamp = Date.parse(readyAt)

  if (!Number.isFinite(timestamp)) return 'نامشخص'

  const minutes = Math.max(0, Math.floor((now - timestamp) / 60000))
  const hours = Math.floor(minutes / 60)
  const remainingMinutes = minutes % 60

  if (hours > 0) {
    return `${toPersianDigits(hours)} ساعت و ${toPersianDigits(remainingMinutes)} دقیقه`
  }

  if (minutes === 0) return 'کمتر از یک دقیقه'

  return `${toPersianDigits(minutes)} دقیقه`
}

function compareOrders(a, b, sortMode) {
  if (sortMode === 'TABLE') {
    return String(a.table_number ?? '').localeCompare(
      String(b.table_number ?? ''),
      undefined,
      { numeric: true },
    )
  }

  const aTime = Date.parse(a.ready_at) || 0
  const bTime = Date.parse(b.ready_at) || 0

  return sortMode === 'NEWEST'
    ? bTime - aTime
    : aTime - bTime
}

export default function ServiceOrdersPage() {
  const [orders, setOrders] = useState([])
  const [sortMode, setSortMode] = useState('OLDEST')
  const [confirmOrder, setConfirmOrder] = useState(null)
  const [busyId, setBusyId] = useState('')
  const [error, setError] = useState('')
  const [hasLoaded, setHasLoaded] = useState(false)
  const [now, setNow] = useState(0)
  const [imageErrors, setImageErrors] = useState(() => new Set())

  const loadOrders = useCallback(async () => {
    try {
      const data = await getServiceReadyOrders()
      setOrders(Array.isArray(data) ? data : [])
      setError('')
    } catch (err) {
      setError(
        err.status === 403
          ? 'این حساب اجازه دسترسی به بخش تحویل سفارش را ندارد.'
          : err.message || 'دریافت سفارش‌ها با خطا مواجه شد.',
      )
    } finally {
      setHasLoaded(true)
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

  useEffect(() => {
    const initialTimeId = window.setTimeout(() => {
      setNow(Date.now())
    }, 0)

    const intervalId = window.setInterval(() => {
      setNow(Date.now())
    }, 15000)

    return () => {
      window.clearTimeout(initialTimeId)
      window.clearInterval(intervalId)
    }
  }, [])

  const sortedOrders = useMemo(
    () => [...orders].sort((a, b) => compareOrders(a, b, sortMode)),
    [orders, sortMode],
  )

  function handleImageError(itemId) {
    setImageErrors(current => {
      const next = new Set(current)
      next.add(String(itemId))
      return next
    })
  }

  async function confirmDelivery() {
    if (!confirmOrder) return

    const order = confirmOrder
    setBusyId(String(order.id))
    setError('')

    try {
      await deliverServiceOrder(order.id)

      setOrders(current =>
        current.filter(item => item.id !== order.id),
      )
      setConfirmOrder(null)
    } catch (err) {
      setError(err.message || 'ثبت تحویل سفارش ناموفق بود.')
    } finally {
      setBusyId('')
    }
  }

  return (
    <section className="workflow-page service-page">
      <header className="service-page__header">
        <div>
          <h1>سفارش‌های آماده تحویل</h1>
          <p className="workflow-muted">
            سفارش‌های آماده‌شده برای تحویل به مشتری
          </p>
        </div>

        <button
          type="button"
          className="workflow-button"
          onClick={loadOrders}
          disabled={Boolean(busyId)}
        >
          به‌روزرسانی
        </button>
      </header>

      {error && (
        <p className="workflow-error" role="alert">
          {error}
        </p>
      )}

      <div className="service-toolbar">
        <strong>
          {toPersianDigits(sortedOrders.length)} سفارش آماده
        </strong>

        <label className="service-sort">
          <span>مرتب‌سازی:</span>
          <select
            value={sortMode}
            onChange={event => setSortMode(event.target.value)}
          >
            <option value="OLDEST">قدیمی‌ترین آماده‌شده</option>
            <option value="NEWEST">جدیدترین آماده‌شده</option>
            <option value="TABLE">شماره میز</option>
          </select>
        </label>
      </div>

      {!hasLoaded && (
        <div className="workflow-empty">در حال دریافت سفارش‌ها...</div>
      )}

      {hasLoaded && !error && sortedOrders.length === 0 && (
        <div className="workflow-empty">
          در حال حاضر سفارش آماده تحویلی وجود ندارد.
        </div>
      )}

      <div className="service-orders">
        {sortedOrders.map(order => (
          <article className="service-order-card" key={order.id}>
            <header className="service-order-card__header">
              <div>
                <strong>
                  میز {toPersianDigits(order.table_number)}
                </strong>
                <small>
                  کد سفارش: {toPersianDigits(String(order.id).slice(0, 8))}
                </small>
              </div>

              <strong className="service-order-total">
                {formatPrice(order.total)}
              </strong>
            </header>

            <div className="service-order-wait">
              زمان انتظار پس از آماده‌شدن:
              <strong>{formatElapsed(order.ready_at, now)}</strong>
            </div>

            {order.customer_note && (
              <div className="service-order-note">
                <strong>توضیحات مشتری:</strong>
                <p>{order.customer_note}</p>
              </div>
            )}

            <div className="service-order-items">
              {(order.items || []).map(item => {
                const itemId = String(item.id)
                const hasImage = Boolean(
                  item.image_url && !imageErrors.has(itemId),
                )

                return (
                  <div className="service-order-item" key={item.id}>
                    <div className="service-order-item__image">
                      {hasImage ? (
                        <img
                          src={item.image_url}
                          alt={item.food_name_snapshot}
                          loading="lazy"
                          onError={() => handleImageError(itemId)}
                        />
                      ) : (
                        <span>تصویر موجود نیست</span>
                      )}
                    </div>

                    <div className="service-order-item__content">
                      <strong>{item.food_name_snapshot}</strong>

                      <span>
                        تعداد: {toPersianDigits(item.quantity)}
                      </span>

                      {item.addons?.length > 0 && (
                        <div className="service-order-item__details">
                          {item.addons.map((addon, index) => (
                            <span key={`${item.id}-${index}`}>
                              {addon.addon_name_snapshot}
                              {' × '}
                              {toPersianDigits(addon.quantity)}
                            </span>
                          ))}
                        </div>
                      )}

                      {item.special_instructions && (
                        <p>
                          توضیحات: {item.special_instructions}
                        </p>
                      )}
                    </div>
                  </div>
                )
              })}
            </div>

            <button
              type="button"
              className="workflow-button workflow-button--primary service-deliver-button"
              disabled={Boolean(busyId)}
              onClick={() => setConfirmOrder(order)}
            >
              تأیید تحویل به مشتری
            </button>
          </article>
        ))}
      </div>

      {confirmOrder && (
        <div
          className="service-dialog-backdrop"
          role="presentation"
          onMouseDown={event => {
            if (event.target === event.currentTarget && !busyId) {
              setConfirmOrder(null)
            }
          }}
        >
          <section
            className="service-dialog"
            role="dialog"
            aria-modal="true"
            aria-labelledby="service-dialog-title"
          >
            <h2 id="service-dialog-title">تأیید تحویل سفارش</h2>

            <p>
              آیا سفارش میز{' '}
              {toPersianDigits(confirmOrder.table_number)}
              {' '}به مشتری تحویل داده شده است؟
            </p>

            <div className="service-dialog__actions">
              <button
                type="button"
                className="workflow-button"
                disabled={Boolean(busyId)}
                onClick={() => setConfirmOrder(null)}
              >
                انصراف
              </button>

              <button
                type="button"
                className="workflow-button workflow-button--primary"
                disabled={Boolean(busyId)}
                onClick={confirmDelivery}
              >
                {busyId
                  ? 'در حال ثبت...'
                  : 'بله، تحویل داده شد'}
              </button>
            </div>
          </section>
        </div>
      )}
    </section>
  )
}