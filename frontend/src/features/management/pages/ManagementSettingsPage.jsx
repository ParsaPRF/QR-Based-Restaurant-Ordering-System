import { useEffect, useState } from 'react'
import {
  getManagementSettings,
  updateManagementSettings,
} from '../services/managementSettingsService.js'
import '../layouts/management-settings.css'

const TEXT_FIELDS = [
  'restaurant_name',
  'tagline',
  'description',
  'about_us',
  'address',
  'phone',
  'email',
  'map_url',
  'opening_time',
  'closing_time',
  'timezone',
]

const IMAGE_FIELDS = [
  { name: 'logo', label: 'لوگوی رستوران', description: 'برای سربرگ و هویت بصری برند' },
  { name: 'hero_image', label: 'تصویر اصلی', description: 'تصویر شاخص صفحه معرفی رستوران' },
  { name: 'about_image', label: 'تصویر داستان ما', description: 'تصویر بخش معرفی و داستان برند' },
]

function normalizeSettings(data) {
  return {
    ...data,
    opening_time: (data.opening_time || '').slice(0, 5),
    closing_time: (data.closing_time || '').slice(0, 5),
    orders_enabled: Boolean(data.orders_enabled),
  }
}

function ImageField({ definition, currentUrl, selectedFile, clearCurrent, onFileChange, onClearChange }) {
  const { name, label, description } = definition

  return (
    <div className="management-settings-image-field">
      <div className="management-settings-image-field__preview">
        {currentUrl && !clearCurrent
          ? <img src={currentUrl} alt={label} />
          : <span aria-hidden="true">تصویری انتخاب نشده</span>}
      </div>
      <div className="management-settings-image-field__body">
        <strong>{label}</strong>
        <small>{description}</small>
        <label className="management-settings-file-input">
          <span>{selectedFile ? 'تغییر فایل انتخاب‌شده' : 'انتخاب تصویر جدید'}</span>
          <input
            type="file"
            accept="image/png,image/jpeg,image/webp"
            onChange={event => onFileChange(name, event.target.files?.[0] || null)}
          />
        </label>
        {selectedFile && (
          <small className="management-settings-file-name">{selectedFile.name}</small>
        )}
        {currentUrl && (
          <label className="management-settings-clear-image">
            <input
              type="checkbox"
              checked={clearCurrent}
              onChange={event => onClearChange(name, event.target.checked)}
            />
            حذف تصویر فعلی هنگام ذخیره
          </label>
        )}
      </div>
    </div>
  )
}

function SettingsError({ message, onRetry, loading }) {
  return (
    <section className="management-settings-state management-settings-state--error">
      <h1>دریافت تنظیمات ناموفق بود</h1>
      <p role="alert">{message}</p>
      <button type="button" className="management-settings-button" onClick={onRetry} disabled={loading}>
        {loading ? 'در حال تلاش...' : 'تلاش مجدد'}
      </button>
    </section>
  )
}

export default function ManagementSettingsPage() {
  const [settings, setSettings] = useState(null)
  const [files, setFiles] = useState({})
  const [clearImages, setClearImages] = useState({})
  const [loading, setLoading] = useState(true)
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState('')
  const [notice, setNotice] = useState('')
  const [reloadKey, setReloadKey] = useState(0)

  useEffect(() => {
    let active = true

    getManagementSettings()
      .then(data => {
        if (!active) return
        setSettings(normalizeSettings(data))
        setError('')
      })
      .catch(requestError => {
        if (!active) return
        setError(
          requestError?.status === 401
            ? 'نشست ورود معتبر نیست. دوباره وارد پنل مدیریت شو.'
            : requestError?.status === 403
              ? 'اجازه مشاهده تنظیمات برای این حساب وجود ندارد.'
              : requestError?.message || 'دریافت تنظیمات رستوران ناموفق بود.',
        )
      })
      .finally(() => {
        if (active) setLoading(false)
      })

    return () => {
      active = false
    }
  }, [reloadKey])

  function updateField(name, value) {
    setSettings(current => ({ ...current, [name]: value }))
    setNotice('')
  }

  function handleFileChange(name, file) {
    setFiles(current => ({ ...current, [name]: file }))
    if (file) {
      setClearImages(current => ({ ...current, [name]: false }))
    }
    setNotice('')
  }

  function handleClearImage(name, checked) {
    setClearImages(current => ({ ...current, [name]: checked }))
    if (checked) {
      setFiles(current => ({ ...current, [name]: null }))
    }
    setNotice('')
  }

  async function handleSubmit(event) {
    event.preventDefault()
    if (saving || !settings) return

    setSaving(true)
    setError('')
    setNotice('')

    const payload = new FormData()
    for (const field of TEXT_FIELDS) {
      payload.append(field, settings[field] ?? '')
    }
    payload.append('orders_enabled', String(settings.orders_enabled))

    for (const image of IMAGE_FIELDS) {
      if (files[image.name]) {
        payload.append(image.name, files[image.name])
      } else if (clearImages[image.name]) {
        payload.append(`clear_${image.name}`, 'true')
      }
    }

    try {
      const updated = await updateManagementSettings(payload)
      setSettings(normalizeSettings(updated))
      setFiles({})
      setClearImages({})
      setNotice('تنظیمات رستوران با موفقیت ذخیره شد.')
    } catch (requestError) {
      setError(requestError.message || 'ذخیره تنظیمات ناموفق بود.')
    } finally {
      setSaving(false)
    }
  }

  function handleRetry() {
    setLoading(true)
    setError('')
    setReloadKey(current => current + 1)
  }

  if (loading && !settings) {
    return (
      <section className="management-settings-state" role="status">
        در حال دریافت تنظیمات رستوران...
      </section>
    )
  }

  if (!settings) {
    return <SettingsError message={error || 'تنظیمات در دسترس نیست.'} onRetry={handleRetry} loading={loading} />
  }

  return (
    <div className="management-settings">
      <header className="management-settings-heading">
        <div>
          <span className="management-settings-eyebrow">GAIA ROOTS · CONFIGURATION</span>
          <h1>تنظیمات رستوران</h1>
          <p>اطلاعات برند، راه‌های ارتباطی و شرایط پذیرش سفارش را مدیریت کن.</p>
        </div>
        <div className={`management-settings-live-status ${settings.currently_accepting_orders ? 'is-open' : 'is-closed'}`}>
          <span aria-hidden="true" />
          {settings.currently_accepting_orders
            ? 'در حال حاضر پذیرش سفارش فعال است'
            : settings.orders_enabled
              ? 'خارج از ساعات کاری'
              : 'پذیرش سفارش غیرفعال است'}
        </div>
      </header>

      {error && <p className="management-settings-alert management-settings-alert--error" role="alert">{error}</p>}
      {notice && <p className="management-settings-alert management-settings-alert--success" role="status">{notice}</p>}

      <form className="management-settings-form" onSubmit={handleSubmit}>
        <section className="management-settings-card" aria-labelledby="settings-brand-title">
          <div className="management-settings-card__heading">
            <span className="management-settings-step">01</span>
            <div>
              <h2 id="settings-brand-title">هویت و داستان برند</h2>
              <p>اطلاعاتی که در صفحه معرفی رستوران نمایش داده می‌شوند.</p>
            </div>
          </div>

          <div className="management-settings-grid">
            <label className="management-settings-field">
              <span>نام رستوران</span>
              <input value={settings.restaurant_name || ''} onChange={event => updateField('restaurant_name', event.target.value)} maxLength={150} />
            </label>
            <label className="management-settings-field">
              <span>شعار برند</span>
              <input value={settings.tagline || ''} onChange={event => updateField('tagline', event.target.value)} maxLength={255} />
            </label>
            <label className="management-settings-field management-settings-field--full">
              <span>معرفی کوتاه</span>
              <textarea rows={3} value={settings.description || ''} onChange={event => updateField('description', event.target.value)} />
            </label>
            <label className="management-settings-field management-settings-field--full">
              <span>داستان رستوران</span>
              <textarea rows={5} value={settings.about_us || ''} onChange={event => updateField('about_us', event.target.value)} />
            </label>
          </div>

          <div className="management-settings-images">
            {IMAGE_FIELDS.map(image => (
              <ImageField
                key={image.name}
                definition={image}
                currentUrl={settings[`${image.name}_url`]}
                selectedFile={files[image.name]}
                clearCurrent={Boolean(clearImages[image.name])}
                onFileChange={handleFileChange}
                onClearChange={handleClearImage}
              />
            ))}
          </div>
        </section>

        <section className="management-settings-card" aria-labelledby="settings-contact-title">
          <div className="management-settings-card__heading">
            <span className="management-settings-step">02</span>
            <div>
              <h2 id="settings-contact-title">اطلاعات تماس و موقعیت</h2>
              <p>راه‌های ارتباطی و نشانی قابل مشاهده برای مشتریان.</p>
            </div>
          </div>

          <div className="management-settings-grid">
            <label className="management-settings-field">
              <span>شماره تماس</span>
              <input dir="ltr" type="tel" value={settings.phone || ''} onChange={event => updateField('phone', event.target.value)} maxLength={30} />
            </label>
            <label className="management-settings-field">
              <span>ایمیل</span>
              <input dir="ltr" type="email" value={settings.email || ''} onChange={event => updateField('email', event.target.value)} />
            </label>
            <label className="management-settings-field management-settings-field--full">
              <span>نشانی</span>
              <textarea rows={3} value={settings.address || ''} onChange={event => updateField('address', event.target.value)} />
            </label>
            <label className="management-settings-field management-settings-field--full">
              <span>لینک نقشه</span>
              <input dir="ltr" type="url" value={settings.map_url || ''} onChange={event => updateField('map_url', event.target.value)} maxLength={500} placeholder="https://..." />
            </label>
          </div>
        </section>

        <section className="management-settings-card" aria-labelledby="settings-operations-title">
          <div className="management-settings-card__heading">
            <span className="management-settings-step">03</span>
            <div>
              <h2 id="settings-operations-title">ساعات کاری و سفارش‌گیری</h2>
              <p>ساعت محلی رستوران و اجازه پذیرش سفارش جدید را تنظیم کن.</p>
            </div>
          </div>

          <div className="management-settings-grid management-settings-grid--operations">
            <label className="management-settings-field">
              <span>شروع فعالیت</span>
              <input dir="ltr" type="time" required value={settings.opening_time || ''} onChange={event => updateField('opening_time', event.target.value)} />
            </label>
            <label className="management-settings-field">
              <span>پایان فعالیت</span>
              <input dir="ltr" type="time" required value={settings.closing_time || ''} onChange={event => updateField('closing_time', event.target.value)} />
            </label>
            <label className="management-settings-field management-settings-field--full">
              <span>منطقه زمانی IANA</span>
              <input dir="ltr" value={settings.timezone || ''} onChange={event => updateField('timezone', event.target.value)} placeholder="Asia/Tehran" required />
              <small>برای نمونه: Asia/Tehran، Europe/Brussels یا UTC</small>
            </label>
          </div>

          <label className="management-settings-order-toggle">
            <span>
              <strong>اجازه پذیرش سفارش جدید</strong>
              <small>با غیرفعال‌کردن این گزینه، Checkout سفارش جدید را نمی‌پذیرد.</small>
            </span>
            <input
              type="checkbox"
              checked={Boolean(settings.orders_enabled)}
              onChange={event => updateField('orders_enabled', event.target.checked)}
            />
          </label>
          <p className="management-settings-note">
            سفارش‌گیری فقط زمانی فعال است که این گزینه روشن باشد و ساعت فعلی در منطقه زمانی رستوران داخل بازه کاری قرار بگیرد. بازه‌هایی که از نیمه‌شب عبور می‌کنند در نسخه فعلی پشتیبانی نمی‌شوند.
          </p>
        </section>

        <footer className="management-settings-footer">
          <span>آخرین بروزرسانی: {settings.updated_at ? new Intl.DateTimeFormat('fa-IR', { dateStyle: 'medium', timeStyle: 'short' }).format(new Date(settings.updated_at)) : '—'}</span>
          <button type="submit" className="management-settings-save" disabled={saving}>
            {saving ? 'در حال ذخیره...' : 'ذخیره تنظیمات'}
          </button>
        </footer>
      </form>
    </div>
  )
}
