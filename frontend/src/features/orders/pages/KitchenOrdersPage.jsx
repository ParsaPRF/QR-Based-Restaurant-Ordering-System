
import {
  useCallback,
  useEffect,
  useMemo,
  useRef,
  useState,
} from 'react'

import { formatPrice } from '../../../shared/utils/formatPrice.js'
import {
  getKitchenOrders,
  updateKitchenItemStatus,
} from '../services/ordersService.js'
import './workflow.css'

const PERSIAN_DIGITS = '۰۱۲۳۴۵۶۷۸۹'

const CUSTOMER_COLORS = [
  '#244a38',
  '#829477',
  '#c97555',
  '#bd9854',
  '#627b87',
  '#907b9b',
]

const FILTERS = [
  { id: 'ALL_ACTIVE', label: 'همه سفارش‌های فعال' },
  { id: 'NEW', label: 'سفارش‌های جدید' },
  { id: 'PREPARATION', label: 'در حال آماده‌سازی' },
  { id: 'READY', label: 'آماده تحویل' },
  { id: 'COMPLETED', label: 'تحویل‌شده امروز' },
]

function toPersianDigits(value) {
  return String(value).replace(
    /\d/g,
    digit => PERSIAN_DIGITS[Number(digit)],
  )
}

function getCustomerKey(order) {
  return order.customer_id == null
    ? `unknown-${order.id}`
    : String(order.customer_id)
}

function getCustomerColor(customerId) {
  let hash = 0

  for (const character of String(customerId)) {
    hash = (hash * 31 + character.charCodeAt(0)) >>> 0
  }

  return CUSTOMER_COLORS[hash % CUSTOMER_COLORS.length]
}

function matchesFilter(order, filter) {
  if (filter === 'ALL_ACTIVE') {
    return ['QUEUED', 'IN_PREPARATION', 'READY'].includes(order.status)
  }

  if (filter === 'NEW') return order.status === 'QUEUED'

  if (filter === 'PREPARATION') {
    return order.status === 'IN_PREPARATION'
  }

  if (filter === 'READY') return order.status === 'READY'

  if (filter === 'COMPLETED') {
    return order.status === 'COMPLETED'
  }

  return false
}

function sortOrders(orders, sortMode) {
  return [...orders].sort((a, b) => {
    if (sortMode === 'TABLE') {
      return String(a.table_number ?? '').localeCompare(
        String(b.table_number ?? ''),
        undefined,
        { numeric: true },
      )
    }

    const aTime = Date.parse(a.created_at) || 0
    const bTime = Date.parse(b.created_at) || 0

    return sortMode === 'NEWEST'
      ? bTime - aTime
      : aTime - bTime
  })
}

function getWaitInfo(createdAt, now) {
  const timestamp = Date.parse(createdAt)
  const minutes = Number.isFinite(timestamp)
    ? Math.max(0, Math.floor((now - timestamp) / 60000))
    : 0

  return {
    minutes,
    level: minutes > 25
      ? 'danger'
      : minutes >= 15
        ? 'warning'
        : 'normal',
  }
}

function getStatusLabel(status) {
  const labels = {
    QUEUED: 'در صف',
    IN_PREPARATION: 'در حال آماده‌سازی',
    READY: 'آماده تحویل',
  }

  return labels[status] || status
}

function getStatusClass(status) {
  const classes = {
    QUEUED: 'kitchen-status--queued',
    IN_PREPARATION: 'kitchen-status--preparation',
    READY: 'kitchen-status--ready',
  }

  return classes[status] || ''
}

export default function KitchenOrdersPage() {
  const [sortMode, setSortMode] = useState('OLDEST')
  const [currentTime, setCurrentTime] = useState(0)
  const [orders, setOrders] = useState([])
  const [error, setError] = useState('')
  const [busyId, setBusyId] = useState('')
  const [activeFilter, setActiveFilter] = useState('ALL_ACTIVE')
  const [expandedCustomerIds, setExpandedCustomerIds] = useState(
    () => new Set(),
  )
  const [imageErrors, setImageErrors] = useState(() => new Set())
  const [hasLoaded, setHasLoaded] = useState(false)

  const previousCustomerIdsRef = useRef(new Set())

  const loadOrders = useCallback(async () => {
    try {
      const data = await getKitchenOrders()
      setOrders(Array.isArray(data) ? data : [])
      setError('')
    } catch (err) {
      setError(
        err.status === 403
          ? 'نقش این حساب اجازه دسترسی به آشپزخانه را ندارد.'
          : err.message || 'دریافت سفارش‌ها با خطا مواجه شد.',
      )
    } finally {
      setHasLoaded(true)
    }
  }, [])

  // Refresh the kitchen queue without overlapping the UI setup.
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

  // Update elapsed order time every 30 seconds.
  useEffect(() => {
    const intervalId = window.setInterval(() => {
      setCurrentTime(Date.now())
    }, 30000)

    return () => window.clearInterval(intervalId)
  }, [])

  const sortedOrders = useMemo(
    () => sortOrders(orders, sortMode),
    [orders, sortMode],
  )

  const customerGroups = useMemo(() => {
    const groups = new Map()

    for (const order of sortedOrders) {
      const customerId = getCustomerKey(order)

      if (!groups.has(customerId)) {
        groups.set(customerId, {
          id: customerId,
          color: getCustomerColor(customerId),
          orders: [],
        })
      }

      groups.get(customerId).orders.push(order)
    }

    return Array.from(groups.values())
  }, [sortedOrders])

  useEffect(() => {
    const currentIds = new Set(
      customerGroups.map(group => group.id),
    )

    const newIds = Array.from(currentIds).filter(
      id => !previousCustomerIdsRef.current.has(id),
    )

    previousCustomerIdsRef.current = currentIds

    if (newIds.length > 0) {
      setExpandedCustomerIds(current => {
        const next = new Set(current)

        newIds.forEach(id => next.add(id))

        return next
      })
    }
  }, [customerGroups])

  const visibleGroups = useMemo(() => {
    return customerGroups
      .map((group, index) => ({
        ...group,
        label: `مشتری ${toPersianDigits(index + 1)}`,
        orders: group.orders.filter(
          order => matchesFilter(order, activeFilter),
        ),
      }))
      .filter(group => group.orders.length > 0)
  }, [customerGroups, activeFilter])

  const filterCounts = useMemo(() => ({
    ALL_ACTIVE: orders.filter(
      order => matchesFilter(order, 'ALL_ACTIVE'),
    ).length,
    NEW: orders.filter(
      order => matchesFilter(order, 'NEW'),
    ).length,
    PREPARATION: orders.filter(
      order => matchesFilter(order, 'PREPARATION'),
    ).length,
    READY: orders.filter(
      order => matchesFilter(order, 'READY'),
    ).length,
    COMPLETED: orders.filter(
      order => matchesFilter(order, 'COMPLETED'),
    ).length,
  }), [orders])

  function toggleCustomerGroup(customerId) {
    setExpandedCustomerIds(current => {
      const next = new Set(current)

      if (next.has(customerId)) {
        next.delete(customerId)
      } else {
        next.add(customerId)
      }

      return next
    })
  }

  function handleImageError(itemId) {
    setImageErrors(current => {
      const next = new Set(current)
      next.add(String(itemId))
      return next
    })
  }

  async function advanceItem(item) {
    const next =
      item.status === 'QUEUED'
        ? 'IN_PREPARATION'
        : 'READY'

    setBusyId(String(item.id))
    setError('')

    try {
      await updateKitchenItemStatus(item.id, next)
      await loadOrders()
    } catch (err) {
      setError(err.message)
    } finally {
      setBusyId('')
    }
  }

  return (
    <section className="workflow-page kitchen-page">
      <header className="kitchen-page__header">
        <div>
          <h1>صف آشپزخانه</h1>
          <p>
            سفارش‌ها هر ۵ ثانیه به‌روزرسانی می‌شوند.
          </p>
        </div>

        <button
          type="button"
          className="workflow-button kitchen-refresh-button"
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

      <nav className="kitchen-filters" aria-label="فیلتر سفارش‌ها">
        {FILTERS.map(filter => (
          <button
            key={filter.id}
            type="button"
            className={`kitchen-filter ${
              activeFilter === filter.id ? 'is-active' : ''
            }`}
            aria-pressed={activeFilter === filter.id}
            onClick={() => setActiveFilter(filter.id)}
          >
            <span>{filter.label}</span>
            <span className="kitchen-filter__count">
              {toPersianDigits(filterCounts[filter.id])}
            </span>
          </button>
        ))}
      </nav>

      <div className="kitchen-toolbar">
        <label className="kitchen-sort">
          <span>مرتب‌سازی:</span>
          <select
            value={sortMode}
            onChange={event => setSortMode(event.target.value)}
          >
            <option value="OLDEST">قدیمی‌ترین سفارش</option>
            <option value="NEWEST">جدیدترین سفارش</option>
            <option value="TABLE">شماره میز</option>
          </select>
        </label>
      </div>

      {!hasLoaded && (
        <div className="workflow-empty">
          در حال دریافت سفارش‌ها...
        </div>
      )}

      {hasLoaded && !error && orders.length === 0 && (
        <div className="workflow-empty kitchen-empty">
          در حال حاضر سفارش پرداخت‌شده‌ای در صف آشپزخانه نیست.
        </div>
      )}

      {hasLoaded && orders.length > 0 && visibleGroups.length === 0 && (
        <div className="workflow-empty kitchen-empty">
          در این دسته‌بندی سفارشی وجود ندارد.
        </div>
      )}

      <div className="kitchen-customer-grid">
        {visibleGroups.map(group => {
          const isExpanded = expandedCustomerIds.has(group.id)
          const ordersCount = group.orders.length
          const contentId = `kitchen-customer-${group.id}`

          return (
            <article
              key={group.id}
              className="kitchen-customer-group"
              style={{ '--kitchen-accent': group.color }}
            >
              <button
                type="button"
                className="kitchen-customer-toggle"
                aria-expanded={isExpanded}
                aria-controls={contentId}
                onClick={() => toggleCustomerGroup(group.id)}
              >
                <span className="kitchen-customer-identity">
                  <span className="kitchen-customer-avatar">
                    م
                  </span>

                  <span className="kitchen-customer-heading">
                    <strong>{group.label}</strong>
                    <small>
                      {toPersianDigits(ordersCount)} سفارش
                    </small>
                  </span>
                </span>

                <span className="kitchen-customer-toggle__end">
                  <span className="kitchen-customer-order-count">
                    {toPersianDigits(ordersCount)}
                  </span>
                  <span
                    className={`kitchen-chevron ${
                      isExpanded ? 'is-expanded' : ''
                    }`}
                    aria-hidden="true"
                  />
                </span>
              </button>

              {isExpanded && (
                <div
                  id={contentId}
                  className="kitchen-customer-orders"
                >
                  {group.orders.map(order => {
                    const orderId = String(order.id)
                    const shortId = toPersianDigits(
                      orderId.slice(0, 8),
                    )
                    const waitInfo = getWaitInfo(
                      order.created_at,
                      currentTime,
                    )

                    return (
                      <article
                        className="kitchen-order-card"
                        key={order.id}
                      >
                        <header className="kitchen-order-card__header">
                          <div>
                            <strong>
                              میز {toPersianDigits(order.table_number)}
                            </strong>
                            <small>
                              کد سفارش: {shortId}
                            </small>
                          </div>

                          <strong className="kitchen-order-total">
                            {formatPrice(order.total)}
                          </strong>
                        </header>

                        <div className="kitchen-order-meta">
                          {order.status === 'QUEUED' && (
                            <span className="kitchen-new-marker">
                              جدید
                            </span>
                          )}

                          {order.status === 'COMPLETED' ? (
                            <span className="kitchen-wait kitchen-wait--completed">
                              تحویل‌شده
                            </span>
                          ) : (
                            <span className={`kitchen-wait kitchen-wait--${waitInfo.level}`}>
                              زمان انتظار: {toPersianDigits(waitInfo.minutes)} دقیقه
                            </span>
                          )}
                        </div>

                        {order.customer_note && (
                          <div className="kitchen-order-note">
                            <strong>توضیحات مشتری:</strong>
                            <p>{order.customer_note}</p>
                          </div>
                        )}

                        <div className="kitchen-order-items">
                          {(order.items || []).map(item => {
                            const itemId = String(item.id)
                            const hasImage = Boolean(
                              item.image_url &&
                              !imageErrors.has(itemId),
                            )

                            const isBusy = busyId === itemId

                            return (
                              <div
                                className="kitchen-product"
                                key={item.id}
                              >
                                <div className="kitchen-product-image">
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

                                <div className="kitchen-product-info">
                                  <div className="kitchen-product-heading">
                                    <strong>
                                      {item.food_name_snapshot}
                                    </strong>

                                    <span className="kitchen-product-quantity">
                                      × {toPersianDigits(item.quantity)}
                                    </span>
                                  </div>

                                  <span
                                    className={`kitchen-status ${getStatusClass(item.status)}`}
                                  >
                                    {getStatusLabel(item.status)}
                                  </span>

                                  {item.addons?.length > 0 && (
                                    <div className="kitchen-product-addons">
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
                                    <p className="kitchen-product-instructions">
                                      توضیحات: {item.special_instructions}
                                    </p>
                                  )}

                                  {item.status !== 'READY' &&
                                    order.status !== 'COMPLETED' && (
                                      <button
                                        type="button"
                                        className="workflow-button workflow-button--primary kitchen-action-button"
                                        disabled={Boolean(busyId)}
                                        onClick={() => advanceItem(item)}
                                      >
                                        {isBusy
                                          ? 'در حال ثبت...'
                                          : item.status === 'QUEUED'
                                            ? 'شروع آماده‌سازی'
                                            : 'آماده شد'}
                                      </button>
                                    )}
                                </div>
                              </div>
                            )
                          })}
                        </div>
                      </article>
                    )
                  })}
                </div>
              )}
            </article>
          )
        })}
      </div>
    </section>
  )
}
