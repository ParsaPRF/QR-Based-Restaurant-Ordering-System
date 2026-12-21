
import { useEffect, useState } from 'react'
import { getManagementDashboard } from '../services/managementService.js'

const numberFormat = new Intl.NumberFormat('fa-IR')

function formatNumber(value) {
  return numberFormat.format(Number(value ?? 0))
}

function formatBusinessDate(value, timezone) {
  if (!value) return '—'

  const [year, month, day] = value.split('-').map(Number)
  const date = new Date(Date.UTC(year, month - 1, day, 12))

  return new Intl.DateTimeFormat('fa-IR', {
    dateStyle: 'full',
    timeZone: timezone || 'Asia/Tehran',
  }).format(date)
}

function MetricCard({ label, value, detail, tone = 'default' }) {
  return (
    <article className={`management-metric management-metric--${tone}`}>
      <span className="management-metric__label">{label}</span>
      <strong className="management-metric__value">
        {formatNumber(value)}
      </strong>
      {detail && (
        <span className="management-metric__detail">{detail}</span>
      )}
    </article>
  )
}

export default function ManagementDashboardPage() {
  const [dashboard, setDashboard] = useState(null)
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(true)
  const [reloadKey, setReloadKey] = useState(0)

  useEffect(() => {
    let cancelled = false

    getManagementDashboard()
      .then(data => {
        if (cancelled) return

        setDashboard(data)
        setError('')
      })
      .catch(err => {
        if (cancelled) return

        setError(
          err?.status === 401
            ? 'نشست ورود معتبر نیست. دوباره وارد پنل مدیریت شو.'
            : err?.status === 403
              ? 'اجازه مشاهده داشبورد برای این حساب وجود ندارد.'
              : err?.message || 'ارتباط با سرور برقرار نشد.',
        )
      })
      .finally(() => {
        if (!cancelled) {
          setLoading(false)
        }
      })

    return () => {
      cancelled = true
    }
  }, [reloadKey])

  function handleRefresh() {
    setLoading(true)
    setError('')
    setReloadKey(current => current + 1)
  }

  if (loading && !dashboard) {
    return (
      <section className="management-state" aria-live="polite">
        در حال دریافت اطلاعات داشبورد...
      </section>
    )
  }

  if (error && !dashboard) {
    return (
      <section className="management-state management-state--error">
        <h1>دریافت داشبورد ناموفق بود</h1>

        <p role="alert">{error}</p>

        <button
          type="button"
          className="management-button"
          onClick={handleRefresh}
          disabled={loading}
        >
          {loading ? 'در حال تلاش...' : 'تلاش مجدد'}
        </button>
      </section>
    )
  }

  if (!dashboard) return null

  return (
    <div className="management-dashboard">
      <div className="management-page-heading">
        <div>
          <span className="management-eyebrow">
            GAIA ROOTS · MANAGEMENT
          </span>

          <h1>داشبورد مدیریت</h1>

          <p>
            {formatBusinessDate(
              dashboard.business_date,
              dashboard.timezone,
            )}
          </p>
        </div>

        <button
          type="button"
          className="management-button management-button--secondary"
          onClick={handleRefresh}
          disabled={loading}
        >
          {loading ? 'در حال بروزرسانی...' : 'بروزرسانی اطلاعات'}
        </button>
      </div>

      {error && (
        <p className="management-inline-error" role="alert">
          {error}
        </p>
      )}

      <section
        className="management-section"
        aria-labelledby="orders-summary-title"
      >
        <div className="management-section__heading">
          <div>
            <span className="management-eyebrow">
              ORDERS OVERVIEW
            </span>

            <h2 id="orders-summary-title">وضعیت سفارش‌ها</h2>
          </div>

          <span
            className={`management-status ${
              dashboard.orders_enabled ? 'is-enabled' : 'is-disabled'
            }`}
          >
            {dashboard.orders_enabled
              ? 'پذیرش سفارش فعال'
              : 'پذیرش سفارش غیرفعال'}
          </span>
        </div>

        <div className="management-metrics-grid">
          <MetricCard
            label="کل سفارش‌های امروز"
            value={dashboard.today_order_count}
            tone="primary"
          />

          <MetricCard
            label="در انتظار پرداخت"
            value={dashboard.pending_payment_count}
          />

          <MetricCard
            label="در صف آماده‌سازی"
            value={dashboard.queued_count}
          />

          <MetricCard
            label="در حال آماده‌سازی"
            value={dashboard.in_preparation_count}
          />

          <MetricCard
            label="آماده تحویل"
            value={dashboard.ready_count}
            tone="success"
          />

          <MetricCard
            label="تکمیل‌شده امروز"
            value={dashboard.completed_today_count}
          />
        </div>
      </section>

      <section
        className="management-section"
        aria-labelledby="restaurant-summary-title"
      >
        <div className="management-section__heading">
          <div>
            <span className="management-eyebrow">
              RESTAURANT OVERVIEW
            </span>

            <h2 id="restaurant-summary-title">وضعیت رستوران</h2>
          </div>
        </div>

        <div className="management-metrics-grid management-metrics-grid--compact">
          <MetricCard
            label="آیتم‌های فعال منو"
            value={dashboard.active_menu_item_count}
          />

          <MetricCard
            label="میزهای فعال"
            value={dashboard.active_table_count}
          />
        </div>

        <div className="management-hours">
          <span>ساعات کاری</span>

          <strong>
            {dashboard.opening_time || '—'}{' '}
            <span aria-hidden="true">تا</span>{' '}
            {dashboard.closing_time || '—'}
          </strong>

          <small>
            منطقه زمانی: {dashboard.timezone || '—'}
          </small>
        </div>
      </section>

      <p className="management-updated-at">
        آخرین دریافت اطلاعات:{' '}
        {dashboard.generated_at
          ? new Intl.DateTimeFormat('fa-IR', {
              dateStyle: 'short',
              timeStyle: 'short',
            }).format(new Date(dashboard.generated_at))
          : '—'}
      </p>
    </div>
  )
}
