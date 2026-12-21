import { useEffect, useState } from 'react'
import {
  Check,
  ChevronLeft,
  ChevronRight,
  CircleAlert,
  Clock3,
  Pencil,
  Plus,
  RefreshCw,
  Search,
  ShieldCheck,
  UserRound,
  Users,
  X,
} from 'lucide-react'

import {
  createManagementStaff,
  getManagementStaff,
  updateManagementStaff,
} from '../services/staffManagementService.js'

import "../layouts/staff-management.css";

const PAGE_SIZE = 10
const ROLE_OPTIONS = [
  { value: 'KITCHEN', label: 'آشپزخانه' },
  { value: 'SERVICE', label: 'سرویس' },
]

function roleLabel(role) {
  return role === 'KITCHEN' ? 'آشپزخانه' : 'سرویس'
}

function formatDate(value) {
  if (!value) return '—'

  return new Intl.DateTimeFormat('fa-IR', {
    dateStyle: 'medium',
    timeStyle: 'short',
  }).format(new Date(value))
}

function errorMessage(error) {
  if (error?.status === 401) return 'نشست ورود معتبر نیست. دوباره وارد پنل مدیریت شو.'
  if (error?.status === 403) return 'این حساب اجازه مدیریت کارکنان را ندارد.'
  if (error?.status === 404) return 'کارمند موردنظر پیدا نشد یا خارج از محدوده دسترسی است.'
  if (error?.status === 409) return 'این شماره موبایل قبلاً در سامانه ثبت شده است.'
  return error?.message || 'عملیات ناموفق بود. دوباره تلاش کن.'
}

function StaffFormModal({ staff, saving, error, onClose, onSubmit }) {
  const isEditing = Boolean(staff)
  const [form, setForm] = useState(() => ({
    phone_number: staff?.phone_number || '',
    first_name: staff?.first_name || '',
    last_name: staff?.last_name || '',
    staff_role: staff?.staff_role || 'KITCHEN',
  }))

  function updateField(event) {
    const { name, value } = event.target
    setForm(current => ({ ...current, [name]: value }))
  }

  function submitForm(event) {
    event.preventDefault()
    const payload = {
      first_name: form.first_name.trim(),
      last_name: form.last_name.trim(),
      staff_role: form.staff_role,
    }

    if (!isEditing) payload.phone_number = form.phone_number.trim()
    onSubmit(payload)
  }

  return (
    <div className="staff-modal-backdrop" role="presentation">
      <section
        className="staff-modal"
        role="dialog"
        aria-modal="true"
        aria-labelledby="staff-form-title"
      >
        <div className="staff-modal__header">
          <div>
            <span className="staff-eyebrow">TEAM MANAGEMENT</span>
            <h2 id="staff-form-title">{isEditing ? 'ویرایش اطلاعات کارمند' : 'افزودن کارمند جدید'}</h2>
          </div>
          <button className="staff-icon-button" type="button" onClick={onClose} disabled={saving} aria-label="بستن">
            <X size={19} />
          </button>
        </div>

        <form className="staff-form" onSubmit={submitForm}>
          {!isEditing && (
            <label className="staff-field">
              <span>شماره موبایل</span>
              <input
                dir="ltr"
                name="phone_number"
                type="tel"
                inputMode="tel"
                autoComplete="tel"
                placeholder="+989121234567"
                value={form.phone_number}
                onChange={updateField}
                required
                maxLength={16}
              />
              <small>کارمند باید پیش از اولین درخواست OTP در این پنل ثبت شود.</small>
            </label>
          )}

          {isEditing && (
            <div className="staff-readonly-phone">
              <span>شماره موبایل ثبت‌شده</span>
              <strong dir="ltr">{staff.phone_number}</strong>
              <small>شماره موبایل از این بخش قابل تغییر نیست.</small>
            </div>
          )}

          <div className="staff-form__two-columns">
            <label className="staff-field">
              <span>نام</span>
              <input name="first_name" value={form.first_name} onChange={updateField} maxLength={150} required />
            </label>
            <label className="staff-field">
              <span>نام خانوادگی</span>
              <input name="last_name" value={form.last_name} onChange={updateField} maxLength={150} required />
            </label>
          </div>

          <label className="staff-field">
            <span>نقش عملیاتی</span>
            <select name="staff_role" value={form.staff_role} onChange={updateField} required>
              {ROLE_OPTIONS.map(option => (
                <option key={option.value} value={option.value}>{option.label}</option>
              ))}
            </select>
          </label>

          {error && <p className="staff-form__error" role="alert">{error}</p>}

          <div className="staff-modal__actions">
            <button className="staff-button staff-button--quiet" type="button" onClick={onClose} disabled={saving}>
              انصراف
            </button>
            <button className="staff-button staff-button--primary" type="submit" disabled={saving}>
              {saving ? 'در حال ذخیره...' : isEditing ? 'ذخیره تغییرات' : 'ایجاد حساب کارمند'}
            </button>
          </div>
        </form>
      </section>
    </div>
  )
}

function ConfirmStatusModal({ staff, saving, onCancel, onConfirm }) {
  if (!staff) return null

  const nextActive = !staff.is_active

  return (
    <div className="staff-modal-backdrop" role="presentation">
      <section className="staff-confirm" role="alertdialog" aria-modal="true" aria-labelledby="staff-confirm-title">
        <span className={`staff-confirm__icon ${nextActive ? 'is-activating' : 'is-deactivating'}`}>
          {nextActive ? <Check size={23} /> : <CircleAlert size={23} />}
        </span>
        <h2 id="staff-confirm-title">{nextActive ? 'فعال‌سازی حساب کارمند' : 'غیرفعال‌سازی حساب کارمند'}</h2>
        <p>
          حساب <strong>{`${staff.first_name} ${staff.last_name}`.trim() || staff.phone_number}</strong>
          {' '} {nextActive ? 'دوباره فعال می‌شود.' : 'غیرفعال می‌شود و دسترسی او قطع خواهد شد.'}
        </p>
        <small>با این تغییر، نشست‌های قبلی کارمند نامعتبر می‌شوند.</small>
        <div className="staff-modal__actions">
          <button className="staff-button staff-button--quiet" type="button" onClick={onCancel} disabled={saving}>انصراف</button>
          <button className={`staff-button ${nextActive ? 'staff-button--primary' : 'staff-button--danger'}`} type="button" onClick={onConfirm} disabled={saving}>
            {saving ? 'در حال انجام...' : nextActive ? 'تأیید فعال‌سازی' : 'تأیید غیرفعال‌سازی'}
          </button>
        </div>
      </section>
    </div>
  )
}

export default function ManagementStaffPage() {
  const [staff, setStaff] = useState([])
  const [count, setCount] = useState(0)
  const [page, setPage] = useState(1)
  const [searchDraft, setSearchDraft] = useState('')
  const [roleDraft, setRoleDraft] = useState('')
  const [activeDraft, setActiveDraft] = useState('')
  const [filters, setFilters] = useState({ search: '', staffRole: '', isActive: '' })
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [reloadKey, setReloadKey] = useState(0)
  const [modalStaff, setModalStaff] = useState(null)
  const [isCreateOpen, setIsCreateOpen] = useState(false)
  const [formError, setFormError] = useState('')
  const [savingForm, setSavingForm] = useState(false)
  const [pendingStatusChange, setPendingStatusChange] = useState(null)
  const [savingStatus, setSavingStatus] = useState(false)
  const [notice, setNotice] = useState('')

  useEffect(() => {
    let cancelled = false

    getManagementStaff({
      ...filters,
      page,
      pageSize: PAGE_SIZE,
    })
      .then(data => {
        if (cancelled) return
        setStaff(Array.isArray(data.results) ? data.results : [])
        setCount(Number(data.count || 0))
        setError('')
      })
      .catch(requestError => {
        if (cancelled) return
        setError(errorMessage(requestError))
      })
      .finally(() => {
        if (!cancelled) setLoading(false)
      })

    return () => {
      cancelled = true
    }
  }, [filters, page, reloadKey])

  function refreshList() {
    setLoading(true)
    setReloadKey(current => current + 1)
  }

  function applyFilters(event) {
    event.preventDefault()
    setLoading(true)
    setError('')
    setNotice('')
    setPage(1)
    setFilters({
      search: searchDraft.trim(),
      staffRole: roleDraft,
      isActive: activeDraft,
    })
    setReloadKey(current => current + 1)
  }

  function clearFilters() {
    setNotice('')
    setSearchDraft('')
    setRoleDraft('')
    setActiveDraft('')
    setLoading(true)
    setPage(1)
    setFilters({ search: '', staffRole: '', isActive: '' })
    setReloadKey(current => current + 1)
  }

  async function saveStaff(payload) {
    setSavingForm(true)
    setFormError('')

    try {
      if (modalStaff) {
        await updateManagementStaff(modalStaff.id, payload)
        setNotice('اطلاعات کارمند با موفقیت به‌روزرسانی شد.')
      } else {
        await createManagementStaff(payload)
        setNotice('حساب کارمند ایجاد شد. اکنون کارمند می‌تواند شماره خود را با OTP تأیید کند.')
      }
      setIsCreateOpen(false)
      setModalStaff(null)
      refreshList()
    } catch (saveError) {
      setFormError(errorMessage(saveError))
    } finally {
      setSavingForm(false)
    }
  }

  async function confirmStatusChange() {
    if (!pendingStatusChange) return

    setSavingStatus(true)
    try {
      await updateManagementStaff(pendingStatusChange.id, {
        is_active: !pendingStatusChange.is_active,
      })
      setNotice(pendingStatusChange.is_active
        ? 'حساب کارمند غیرفعال شد و نشست‌های قبلی او باطل شدند.'
        : 'حساب کارمند فعال شد و نشست‌های قبلی او باطل شدند.')
      setPendingStatusChange(null)
      refreshList()
    } catch (statusError) {
      setError(errorMessage(statusError))
      setPendingStatusChange(null)
    } finally {
      setSavingStatus(false)
    }
  }

  function changePage(nextPage) {
    if (nextPage < 1 || nextPage > totalPages || nextPage === page) return
    setLoading(true)
    setPage(nextPage)
  }

  const totalPages = Math.max(1, Math.ceil(count / PAGE_SIZE))
  const firstRow = count === 0 ? 0 : (page - 1) * PAGE_SIZE + 1
  const lastRow = Math.min(page * PAGE_SIZE, count)

  return (
    <div className="management-staff-page">
      <div className="staff-page-heading">
        <div>
          <span className="staff-eyebrow">GAIA ROOTS · TEAM</span>
          <h1>مدیریت کارکنان</h1>
          <p>حساب‌های عملیاتی آشپزخانه و سرویس را مدیریت کن.</p>
        </div>
        <div className="staff-page-heading__actions">
          <button className="staff-button staff-button--quiet" type="button" onClick={refreshList} disabled={loading}>
            <RefreshCw size={16} className={loading ? 'staff-spin' : ''} />
            بروزرسانی
          </button>
          <button className="staff-button staff-button--primary" type="button" onClick={() => {
            setFormError('')
            setModalStaff(null)
            setIsCreateOpen(true)
          }}>
            <Plus size={17} />
            افزودن کارمند
          </button>
        </div>
      </div>

      <section className="staff-overview" aria-label="خلاصه کارکنان">
        <article className="staff-overview-card">
          <span className="staff-overview-card__icon"><Users size={19} /></span>
          <span className="staff-overview-card__label">کل کارکنان منطبق با فیلتر</span>
          <strong>{new Intl.NumberFormat('fa-IR').format(count)}</strong>
        </article>
        <article className="staff-overview-card">
          <span className="staff-overview-card__icon"><ShieldCheck size={19} /></span>
          <span className="staff-overview-card__label">کارکنان فعال در این صفحه</span>
          <strong>{new Intl.NumberFormat('fa-IR').format(staff.filter(item => item.is_active).length)}</strong>
        </article>
        <article className="staff-overview-card">
          <span className="staff-overview-card__icon"><Clock3 size={19} /></span>
          <span className="staff-overview-card__label">در انتظار تأیید شماره در این صفحه</span>
          <strong>{new Intl.NumberFormat('fa-IR').format(staff.filter(item => !item.phone_verified_at).length)}</strong>
        </article>
      </section>

      <section className="staff-panel">
        <form className="staff-filters" onSubmit={applyFilters}>
          <label className="staff-search-field">
            <Search size={18} aria-hidden="true" />
            <span className="sr-only">جست‌وجوی کارکنان</span>
            <input
              type="search"
              placeholder="جست‌وجو بر اساس نام یا شماره موبایل..."
              value={searchDraft}
              onChange={event => setSearchDraft(event.target.value)}
            />
          </label>
          <label className="staff-filter-field">
            <span>نقش</span>
            <select value={roleDraft} onChange={event => setRoleDraft(event.target.value)}>
              <option value="">همه نقش‌ها</option>
              {ROLE_OPTIONS.map(option => <option key={option.value} value={option.value}>{option.label}</option>)}
            </select>
          </label>
          <label className="staff-filter-field">
            <span>وضعیت حساب</span>
            <select value={activeDraft} onChange={event => setActiveDraft(event.target.value)}>
              <option value="">همه وضعیت‌ها</option>
              <option value="true">فعال</option>
              <option value="false">غیرفعال</option>
            </select>
          </label>
          <button className="staff-button staff-button--primary" type="submit" disabled={loading}>
            <Search size={16} /> اعمال فیلتر
          </button>
          <button className="staff-button staff-button--quiet" type="button" onClick={clearFilters} disabled={loading}>
            پاک‌کردن
          </button>
        </form>

        {notice && (
          <div className="staff-notice" role="status">
            <Check size={17} />
            <span>{notice}</span>
            <button type="button" onClick={() => setNotice('')} aria-label="بستن پیام"><X size={16} /></button>
          </div>
        )}

        {error && (
          <div className="staff-error" role="alert">
            <CircleAlert size={18} />
            <span>{error}</span>
            <button className="staff-button staff-button--quiet" type="button" onClick={refreshList}>تلاش مجدد</button>
          </div>
        )}

        {loading ? (
          <div className="staff-state" role="status">در حال دریافت فهرست کارکنان...</div>
        ) : !error && staff.length === 0 ? (
          <div className="staff-state staff-state--empty">
            <span><UserRound size={28} /></span>
            <strong>کارمندی پیدا نشد</strong>
            <p>فیلترها را تغییر بده یا حساب کارمند جدیدی ایجاد کن.</p>
            <button className="staff-button staff-button--primary" type="button" onClick={() => {
              setFormError('')
              setModalStaff(null)
              setIsCreateOpen(true)
            }}><Plus size={16} /> افزودن کارمند</button>
          </div>
        ) : !error ? (
          <>
            <div className="staff-table-wrap">
              <table className="staff-table">
                <thead>
                  <tr>
                    <th>کارمند</th>
                    <th>شماره موبایل</th>
                    <th>نقش</th>
                    <th>تأیید شماره</th>
                    <th>وضعیت حساب</th>
                    <th>تاریخ ایجاد</th>
                    <th>عملیات</th>
                  </tr>
                </thead>
                <tbody>
                  {staff.map(item => (
                    <tr key={item.id}>
                      <td>
                        <div className="staff-person-cell">
                          <span className="staff-person-avatar">{(item.first_name || item.phone_number || 'ک').slice(0, 1)}</span>
                          <span>
                            <strong>{`${item.first_name} ${item.last_name}`.trim() || 'بدون نام'}</strong>
                            <small>شناسه: {new Intl.NumberFormat('fa-IR').format(item.id)}</small>
                          </span>
                        </div>
                      </td>
                      <td dir="ltr" className="staff-phone-cell">{item.phone_number}</td>
                      <td><span className={`staff-role-badge staff-role-badge--${item.staff_role.toLowerCase()}`}>{roleLabel(item.staff_role)}</span></td>
                      <td>
                        <span className={`staff-verification ${item.phone_verified_at ? 'is-verified' : 'is-pending'}`}>
                          {item.phone_verified_at ? 'تأییدشده' : 'در انتظار OTP'}
                        </span>
                      </td>
                      <td>
                        <span className={`staff-active-badge ${item.is_active ? 'is-active' : 'is-inactive'}`}>
                          {item.is_active ? 'فعال' : 'غیرفعال'}
                        </span>
                      </td>
                      <td className="staff-date-cell">{formatDate(item.date_joined)}</td>
                      <td>
                        <div className="staff-row-actions">
                          <button className="staff-icon-button" type="button" onClick={() => {
                            setFormError('')
                            setModalStaff(item)
                            setIsCreateOpen(false)
                          }} aria-label="ویرایش کارمند"><Pencil size={16} /></button>
                          <button
                            className={`staff-icon-button ${item.is_active ? 'is-danger' : 'is-positive'}`}
                            type="button"
                            onClick={() => setPendingStatusChange(item)}
                            aria-label={item.is_active ? 'غیرفعال‌سازی کارمند' : 'فعال‌سازی کارمند'}
                          >
                            {item.is_active ? <X size={17} /> : <Check size={17} />}
                          </button>
                        </div>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>

            <div className="staff-pagination">
              <span>نمایش {new Intl.NumberFormat('fa-IR').format(firstRow)} تا {new Intl.NumberFormat('fa-IR').format(lastRow)} از {new Intl.NumberFormat('fa-IR').format(count)} کارمند</span>
              <div>
                <button type="button" className="staff-page-button" onClick={() => changePage(page - 1)} disabled={page <= 1 || loading} aria-label="صفحه قبل"><ChevronRight size={17} /></button>
                <span>صفحه {new Intl.NumberFormat('fa-IR').format(page)} از {new Intl.NumberFormat('fa-IR').format(totalPages)}</span>
                <button type="button" className="staff-page-button" onClick={() => changePage(page + 1)} disabled={page >= totalPages || loading} aria-label="صفحه بعد"><ChevronLeft size={17} /></button>
              </div>
            </div>
          </>
        ) : null}
      </section>

      {(isCreateOpen || modalStaff) && (
        <StaffFormModal
          key={modalStaff ? `edit-${modalStaff.id}` : 'create-staff'}
          staff={modalStaff}
          saving={savingForm}
          error={formError}
          onClose={() => {
            if (savingForm) return
            setIsCreateOpen(false)
            setModalStaff(null)
            setFormError('')
          }}
          onSubmit={saveStaff}
        />
      )}

      <ConfirmStatusModal
        staff={pendingStatusChange}
        saving={savingStatus}
        onCancel={() => {
          if (!savingStatus) setPendingStatusChange(null)
        }}
        onConfirm={confirmStatusChange}
      />
    </div>
  )
}
