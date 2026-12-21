import { useCallback, useEffect, useMemo, useState } from 'react'
import {
  activateManagementTable,
  createManagementTable,
  deactivateManagementTable,
  getManagementTables,
  resetManagementTableAccessCode,
  revokeAllManagementTableQrs,
  revokeManagementTableQr,
  rotateManagementTableQr,
  updateManagementTable,
} from '../services/tablesManagementService.js'
import '../layouts/tables-management.css'

const PAGE_SIZE = 12

function toEnglishDigits(value) {
  return String(value ?? '').replace(/[۰-۹٠-٩]/g, digit => {
    const fa = '۰۱۲۳۴۵۶۷۸۹'
    const ar = '٠١٢٣٤٥٦٧٨٩'
    const index = fa.indexOf(digit)
    return String(index >= 0 ? index : ar.indexOf(digit))
  })
}

function formatDate(value) {
  if (!value) return '—'
  const date = new Date(value)
  if (Number.isNaN(date.getTime())) return '—'
  return new Intl.DateTimeFormat('fa-IR', {
    dateStyle: 'medium',
    timeStyle: 'short',
  }).format(date)
}

function getTableNumber(table) {
  return toEnglishDigits(table?.table_number).replace(/[0-9]/g, digit => '۰۱۲۳۴۵۶۷۸۹'[Number(digit)])
}

function getQrStatusLabel(table) {
  if (table.qr_status === 'active') return 'فعال'
  if (table.qr_status === 'expired') return 'منقضی شده'
  return 'باطل / ایجاد نشده'
}

function Modal({ title, description, onClose, children, wide = false }) {
  useEffect(() => {
    function onKeyDown(event) {
      if (event.key === 'Escape') onClose()
    }
    window.addEventListener('keydown', onKeyDown)
    return () => window.removeEventListener('keydown', onKeyDown)
  }, [onClose])

  return (
    <div className="tables-modal-backdrop" onMouseDown={event => {
      if (event.target === event.currentTarget) onClose()
    }}>
      <section
        className={`tables-modal${wide ? ' tables-modal--wide' : ''}`}
        role="dialog"
        aria-modal="true"
        aria-labelledby="tables-modal-title"
      >
        <header className="tables-modal__header">
          <div>
            <h2 id="tables-modal-title">{title}</h2>
            {description && <p>{description}</p>}
          </div>
          <button className="tables-icon-button" type="button" onClick={onClose} aria-label="بستن پنجره">×</button>
        </header>
        {children}
      </section>
    </div>
  )
}

function TableForm({ initialTable, busy, onCancel, onSubmit }) {
  const [tableNumber, setTableNumber] = useState(initialTable?.table_number ?? '')
  const [accessCode, setAccessCode] = useState('')
  const [formError, setFormError] = useState('')
  const isEditing = Boolean(initialTable)

  function submit(event) {
    event.preventDefault()
    const normalizedNumber = toEnglishDigits(tableNumber).trim()
    const normalizedCode = toEnglishDigits(accessCode).trim()

    if (!/^\d{1,3}$/.test(normalizedNumber)) {
      setFormError('شماره میز باید یک تا سه رقم باشد.')
      return
    }
    if (!isEditing && !/^\d{6}$/.test(normalizedCode)) {
      setFormError('کد دسترسی باید دقیقاً شش رقم باشد.')
      return
    }

    setFormError('')
    onSubmit(isEditing
      ? { table_number: normalizedNumber }
      : { table_number: normalizedNumber, access_code: normalizedCode })
  }

  return (
    <form className="tables-form" onSubmit={submit}>
      <label className="tables-field">
        <span>شماره میز</span>
        <input
          autoFocus
          inputMode="numeric"
          maxLength={3}
          value={tableNumber}
          onChange={event => setTableNumber(event.target.value)}
          placeholder="مثلاً ۱۲"
          required
        />
      </label>

      {!isEditing && (
        <label className="tables-field">
          <span>کد دسترسی شش‌رقمی</span>
          <input
            inputMode="numeric"
            autoComplete="off"
            maxLength={6}
            value={accessCode}
            onChange={event => setAccessCode(event.target.value)}
            placeholder="۶ رقم دلخواه"
            required
          />
          <small>این کد پس از ساخت فقط همین بار نمایش داده می‌شود. آن را در اختیار کارکنان مجاز قرار بده.</small>
        </label>
      )}

      {formError && <p className="tables-form__error" role="alert">{formError}</p>}
      <footer className="tables-form__actions">
        <button className="tables-button tables-button--quiet" type="button" onClick={onCancel} disabled={busy}>انصراف</button>
        <button className="tables-button tables-button--primary" type="submit" disabled={busy}>
          {busy ? 'در حال ثبت...' : isEditing ? 'ذخیره تغییرات' : 'ساخت میز'}
        </button>
      </footer>
    </form>
  )
}

function OneTimeResult({ result, onClose, onCopy }) {
  const tableNumber = result.table?.table_number
  const hasQr = Boolean(result.qr_code_data_url)

  function downloadQr() {
    if (!result.qr_code_data_url) return
    const anchor = document.createElement('a')
    anchor.href = result.qr_code_data_url
    anchor.download = `table-${toEnglishDigits(tableNumber || 'qr')}-qr.png`
    document.body.appendChild(anchor)
    anchor.click()
    anchor.remove()
  }

  function printQr() {
    if (!result.qr_code_data_url) return
    const printWindow = window.open('', '_blank', 'width=600,height=700')
    if (!printWindow) return
    printWindow.document.write(`<!doctype html><html lang="fa"><head><meta charset="utf-8"><title>QR میز ${tableNumber ?? ''}</title><style>body{font-family:Arial,sans-serif;display:grid;place-items:center;min-height:90vh;text-align:center}img{width:320px;max-width:80vw}p{direction:ltr;word-break:break-all}</style></head><body><main><h1>میز ${tableNumber ?? ''}</h1><img src="${result.qr_code_data_url}" alt="QR میز"><p>${result.qr_url ?? ''}</p></main><script>window.onload=()=>window.print()</script></body></html>`)
    printWindow.document.close()
  }

  return (
    <Modal
      title="اطلاعات محرمانه میز"
      description="این اطلاعات فقط در همین مرحله نمایش داده می‌شوند. پیش از بستن پنجره، موارد لازم را ذخیره کن."
      onClose={onClose}
      wide={hasQr}
    >
      <div className="tables-secret-result">
        <div className="tables-secret-result__summary">
          <span className="tables-eyebrow">میز {getTableNumber(result.table)}</span>
          {result.access_code && (
            <div className="tables-secret-code">
              <span>کد دسترسی جدید</span>
              <strong dir="ltr">{result.access_code}</strong>
              <button type="button" className="tables-button tables-button--quiet" onClick={() => onCopy(result.access_code)}>کپی کد</button>
            </div>
          )}
          {result.qr_url && (
            <div className="tables-secret-url">
              <span>پیوند QR</span>
              <code dir="ltr">{result.qr_url}</code>
              <button type="button" className="tables-button tables-button--quiet" onClick={() => onCopy(result.qr_url)}>کپی پیوند</button>
            </div>
          )}
          {result.table?.qr_token_expires_at && (
            <div className="tables-secret-expiry">
              <span>اعتبار QR تا</span>
              <strong>{formatDate(result.table.qr_token_expires_at)}</strong>
            </div>
          )}
        </div>
        {hasQr && (
          <div className="tables-qr-preview">
            <img src={result.qr_code_data_url} alt={`کد QR میز ${tableNumber}`} />
            <div className="tables-qr-preview__actions">
              <button type="button" className="tables-button tables-button--primary" onClick={downloadQr}>دانلود PNG</button>
              <button type="button" className="tables-button tables-button--quiet" onClick={printQr}>چاپ QR</button>
            </div>
          </div>
        )}
      </div>
      <footer className="tables-form__actions">
        <button type="button" className="tables-button tables-button--primary" onClick={onClose}>متوجه شدم</button>
      </footer>
    </Modal>
  )
}

export default function ManagementTablesPage() {
  const [tables, setTables] = useState([])
  const [count, setCount] = useState(0)
  const [page, setPage] = useState(1)
  const [searchInput, setSearchInput] = useState('')
  const [search, setSearch] = useState('')
  const [activeFilter, setActiveFilter] = useState('')
  const [loading, setLoading] = useState(true)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const [notice, setNotice] = useState('')
  const [formTable, setFormTable] = useState(null)
  const [formOpen, setFormOpen] = useState(false)
  const [result, setResult] = useState(null)
  const [pendingAction, setPendingAction] = useState(null)
  const [resetTable, setResetTable] = useState(null)
  const [newAccessCode, setNewAccessCode] = useState('')
  const [resetError, setResetError] = useState('')

  const totalPages = Math.max(1, Math.ceil(count / PAGE_SIZE))

  const requestTables = useCallback(() => {
    return getManagementTables({
      search,
      isActive: activeFilter,
      page,
      pageSize: PAGE_SIZE,
    })
  }, [activeFilter, page, search])

  const loadTables = useCallback(async () => {
    try {
      const data = await requestTables()
      setTables(Array.isArray(data.results) ? data.results : [])
      setCount(Number(data.count) || 0)
      setError('')
    } catch (loadError) {
      setError(loadError.message || 'دریافت فهرست میزها ناموفق بود.')
    } finally {
      setLoading(false)
    }
  }, [requestTables])

  useEffect(() => {
    let active = true

    requestTables()
      .then(data => {
        if (!active) return
        setTables(Array.isArray(data.results) ? data.results : [])
        setCount(Number(data.count) || 0)
        setError('')
      })
      .catch(loadError => {
        if (active) {
          setError(loadError.message || 'دریافت فهرست میزها ناموفق بود.')
        }
      })
      .finally(() => {
        if (active) setLoading(false)
      })

    return () => {
      active = false
    }
  }, [requestTables])

  const activeCount = useMemo(() => tables.filter(table => table.is_active).length, [tables])
  const sessionsCount = useMemo(() => tables.reduce((sum, table) => sum + (Number(table.active_sessions_count) || 0), 0), [tables])

  function handleSearchSubmit(event) {
    event.preventDefault()
    const nextSearch = searchInput.trim()
    setError('')
    setLoading(true)

    if (nextSearch === search && page === 1) {
      void loadTables()
      return
    }

    setPage(1)
    setSearch(nextSearch)
  }

  async function handleFormSubmit(payload) {
    setBusy(true)
    setError('')
    try {
      if (formTable) {
        await updateManagementTable(formTable.id, payload)
        setNotice('شماره میز با موفقیت به‌روزرسانی شد.')
      } else {
        const response = await createManagementTable(payload)
        setResult(response)
        setNotice('میز جدید با موفقیت ساخته شد.')
      }
      setFormOpen(false)
      setFormTable(null)
      setLoading(true)
      await loadTables()
    } catch (saveError) {
      setError(saveError.message || 'ثبت اطلاعات میز ناموفق بود.')
    } finally {
      setBusy(false)
    }
  }

  async function runPendingAction() {
    if (!pendingAction) return
    const { type, table } = pendingAction
    setBusy(true)
    setError('')
    try {
      if (type === 'deactivate') {
        await deactivateManagementTable(table.id)
        setNotice(`میز ${getTableNumber(table)} غیرفعال شد و نشست‌های فعال آن لغو شدند.`)
      } else if (type === 'activate') {
        await activateManagementTable(table.id)
        setNotice(`میز ${getTableNumber(table)} فعال شد.`)
      } else if (type === 'rotate') {
        const response = await rotateManagementTableQr(table.id)
        setResult(response)
        setNotice(`QR جدید برای میز ${getTableNumber(table)} ساخته شد.`)
      } else if (type === 'revoke_qr') {
        await revokeManagementTableQr(table.id)
        setNotice(`QR میز ${getTableNumber(table)} باطل شد. نشست‌های فعال تغییری نکردند.`)
      } else if (type === 'revoke_all') {
        const response = await revokeAllManagementTableQrs()
        setNotice(`${Number(response.revoked_count || 0).toLocaleString('fa-IR')} QR باطل شد. نشست‌های فعال تغییری نکردند.`)
      }
      setPendingAction(null)
      setLoading(true)
      await loadTables()
    } catch (actionError) {
      setError(actionError.message || 'اجرای عملیات ناموفق بود.')
      setPendingAction(null)
    } finally {
      setBusy(false)
    }
  }

  async function handleResetCode(event) {
    event.preventDefault()
    const normalizedCode = toEnglishDigits(newAccessCode).trim()
    if (!/^\d{6}$/.test(normalizedCode)) {
      setResetError('کد دسترسی باید دقیقاً شش رقم باشد.')
      return
    }

    setBusy(true)
    setResetError('')
    try {
      const response = await resetManagementTableAccessCode(resetTable.id, normalizedCode)
      setResetTable(null)
      setNewAccessCode('')
      setResult(response)
      setNotice(`کد دسترسی میز ${getTableNumber(response.table)} بازنشانی شد.`)
      setLoading(true)
      await loadTables()
    } catch (resetFailure) {
      setResetError(resetFailure.message || 'بازنشانی کد دسترسی ناموفق بود.')
    } finally {
      setBusy(false)
    }
  }

  async function copyValue(value) {
    try {
      await navigator.clipboard.writeText(String(value))
      setNotice('در کلیپ‌بورد کپی شد.')
    } catch {
      setNotice('کپی خودکار در این مرورگر در دسترس نیست؛ مقدار را انتخاب و دستی کپی کن.')
    }
  }

  function openCreateForm() {
    setFormTable(null)
    setFormOpen(true)
  }

  function closeResult() {
    setResult(null)
  }

  return (
    <section className="tables-management-page" dir="rtl">
      <header className="tables-page-heading">
        <div>
          <span className="tables-eyebrow">مدیریت فضای رستوران</span>
          <h1>مدیریت میزها</h1>
          <p>میزها، کدهای دسترسی و کدهای QR هر میز را مدیریت کن.</p>
        </div>
        <div className="tables-heading-actions">
          <button
            type="button"
            className="tables-button tables-button--danger"
            onClick={() => setPendingAction({ type: 'revoke_all' })}
            disabled={loading}
          >
            ابطال تمام QRها
          </button>
          <button type="button" className="tables-button tables-button--primary" onClick={openCreateForm}>
            <span aria-hidden="true">＋</span> افزودن میز
          </button>
        </div>
      </header>

      {notice && (
        <div className="tables-alert tables-alert--success" role="status">
          <span>{notice}</span>
          <button type="button" onClick={() => setNotice('')} aria-label="بستن پیام">×</button>
        </div>
      )}
      {error && (
        <div className="tables-alert tables-alert--error" role="alert">
          <span>{error}</span>
          <button type="button" onClick={() => setError('')} aria-label="بستن پیام">×</button>
        </div>
      )}

      <div className="tables-stat-grid">
        <article className="tables-stat-card">
          <span>کل میزهای این صفحه</span>
          <strong>{loading ? '…' : tables.length.toLocaleString('fa-IR')}</strong>
          <small>از {count.toLocaleString('fa-IR')} میز ثبت‌شده</small>
        </article>
        <article className="tables-stat-card">
          <span>میزهای فعال در این صفحه</span>
          <strong>{loading ? '…' : activeCount.toLocaleString('fa-IR')}</strong>
          <small>قابل استفاده برای مشتریان</small>
        </article>
        <article className="tables-stat-card">
          <span>نشست‌های فعال در این صفحه</span>
          <strong>{loading ? '…' : sessionsCount.toLocaleString('fa-IR')}</strong>
          <small>نشست‌های معتبر و منقضی‌نشده</small>
        </article>
      </div>

      <div className="tables-list-panel">
        <div className="tables-list-panel__top">
          <div>
            <h2>فهرست میزها</h2>
            <p>وضعیت و اطلاعات عملیاتی میزها را مشاهده کن.</p>
          </div>
          <form className="tables-filters" onSubmit={handleSearchSubmit}>
            <label className="tables-search-field">
              <span className="sr-only">جست‌وجو بر اساس شماره میز</span>
              <input
                type="search"
                value={searchInput}
                onChange={event => setSearchInput(event.target.value)}
                placeholder="جست‌وجوی شماره میز..."
              />
            </label>
            <select
              aria-label="فیلتر وضعیت میز"
              value={activeFilter}
              onChange={event => {
                const nextFilter = event.target.value
                if (nextFilter === activeFilter && page === 1) return
                setError('')
                setLoading(true)
                setActiveFilter(nextFilter)
                setPage(1)
              }}
            >
              <option value="">همه وضعیت‌ها</option>
              <option value="true">فقط فعال</option>
              <option value="false">فقط غیرفعال</option>
            </select>
            <button type="submit" className="tables-button tables-button--quiet">جست‌وجو</button>
          </form>
        </div>

        {loading ? (
          <div className="tables-state"><span className="tables-spinner" /> در حال دریافت فهرست میزها...</div>
        ) : tables.length === 0 ? (
          <div className="tables-empty-state">
            <span className="tables-empty-state__icon" aria-hidden="true">▦</span>
            <h3>{search || activeFilter ? 'میزی با این مشخصات پیدا نشد' : 'هنوز میزی ثبت نشده است'}</h3>
            <p>{search || activeFilter ? 'فیلترها را تغییر بده یا جست‌وجو را پاک کن.' : 'برای شروع، اولین میز رستوران را ایجاد کن.'}</p>
            {!search && !activeFilter && <button className="tables-button tables-button--primary" type="button" onClick={openCreateForm}>ساخت اولین میز</button>}
          </div>
        ) : (
          <>
            <div className="tables-table-wrap">
              <table className="tables-data-table">
                <thead>
                  <tr>
                    <th>میز</th>
                    <th>وضعیت</th>
                    <th>نشست فعال</th>
                    <th>QR</th>
                    <th>کد دسترسی</th>
                    <th>آخرین به‌روزرسانی</th>
                    <th>عملیات</th>
                  </tr>
                </thead>
                <tbody>
                  {tables.map(table => (
                    <tr key={table.id}>
                      <td><strong className="tables-number">{getTableNumber(table)}</strong></td>
                      <td>
                        <span className={`tables-status ${table.is_active ? 'is-active' : 'is-inactive'}`}>
                          <i /> {table.is_active ? 'فعال' : 'غیرفعال'}
                        </span>
                      </td>
                      <td><span className="tables-session-count">{Number(table.active_sessions_count || 0).toLocaleString('fa-IR')}</span></td>
                      <td>
                        <div className="tables-qr-status">
                          <span className={`tables-availability${table.qr_status === 'active' ? ' is-available' : table.qr_status === 'expired' ? ' is-expired' : ''}`}>
                            {getQrStatusLabel(table)}
                          </span>
                          {table.qr_token_expires_at && <small>انقضا: {formatDate(table.qr_token_expires_at)}</small>}
                        </div>
                      </td>
                      <td><span className={table.has_access_code ? 'tables-availability is-available' : 'tables-availability'}>{table.has_access_code ? 'تنظیم شده' : 'ندارد'}</span></td>
                      <td className="tables-date-cell">{formatDate(table.updated_at)}</td>
                      <td>
                        <div className="tables-row-actions">
                          <button type="button" onClick={() => { setFormTable(table); setFormOpen(true) }}>ویرایش</button>
                          <button type="button" onClick={() => setPendingAction({ type: 'rotate', table })}>QR جدید</button>
                          {table.has_qr_code && (
                            <button className="is-danger" type="button" onClick={() => setPendingAction({ type: 'revoke_qr', table })}>ابطال QR</button>
                          )}
                          <button type="button" onClick={() => { setResetTable(table); setNewAccessCode(''); setResetError('') }}>کد دسترسی</button>
                          {table.is_active
                            ? <button className="is-danger" type="button" onClick={() => setPendingAction({ type: 'deactivate', table })}>غیرفعال‌سازی</button>
                            : <button className="is-positive" type="button" onClick={() => setPendingAction({ type: 'activate', table })}>فعال‌سازی</button>}
                        </div>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>

            <footer className="tables-pagination">
              <span>نمایش {(Math.min((page - 1) * PAGE_SIZE + 1, count)).toLocaleString('fa-IR')} تا {Math.min(page * PAGE_SIZE, count).toLocaleString('fa-IR')} از {count.toLocaleString('fa-IR')}</span>
              <div>
                <button type="button" className="tables-button tables-button--quiet" disabled={page <= 1} onClick={() => { setLoading(true); setPage(current => current - 1) }}>قبلی</button>
                <span>صفحه {page.toLocaleString('fa-IR')} از {totalPages.toLocaleString('fa-IR')}</span>
                <button type="button" className="tables-button tables-button--quiet" disabled={page >= totalPages} onClick={() => { setLoading(true); setPage(current => current + 1) }}>بعدی</button>
              </div>
            </footer>
          </>
        )}
      </div>

      {formOpen && (
        <Modal
          title={formTable ? 'ویرایش میز' : 'افزودن میز جدید'}
          description={formTable ? 'در این بخش فقط شماره میز قابل تغییر است.' : 'شماره میز و کد دسترسی اولیه را وارد کن.'}
          onClose={() => { if (!busy) { setFormOpen(false); setFormTable(null) } }}
        >
          <TableForm
            initialTable={formTable}
            busy={busy}
            onCancel={() => { setFormOpen(false); setFormTable(null) }}
            onSubmit={handleFormSubmit}
          />
        </Modal>
      )}

      {pendingAction && (
        <Modal
          title={pendingAction.type === 'revoke_all'
            ? 'ابطال تمام QRهای رستوران'
            : pendingAction.type === 'revoke_qr'
              ? 'ابطال QR میز'
              : pendingAction.type === 'rotate'
                ? 'تولید QR جدید'
                : pendingAction.type === 'deactivate'
                  ? 'غیرفعال‌سازی میز'
                  : 'فعال‌سازی میز'}
          description={pendingAction.type === 'revoke_all'
            ? 'تمام QRهای صادرشده برای میزهای رستوران فوراً باطل می‌شوند. نشست‌های فعال مشتریان و سفارش‌های در جریان دست‌نخورده باقی می‌مانند.'
            : pendingAction.type === 'revoke_qr'
              ? 'QR این میز فوراً باطل می‌شود و دیگر قابل اسکن نخواهد بود. نشست‌های فعال این میز لغو نمی‌شوند.'
              : pendingAction.type === 'rotate'
                ? (pendingAction.table.has_qr_code
                  ? 'QR فعلی این میز بلافاصله باطل و QR تازه‌ای با مهلت اعتبار جدید ساخته می‌شود.'
                  : 'یک QR جدید برای این میز تولید می‌شود.')
                : pendingAction.type === 'deactivate'
                  ? 'با غیرفعال‌سازی، نشست‌های فعال این میز نیز لغو می‌شوند و مشتریان نمی‌توانند از آن استفاده کنند.'
                  : 'این میز دوباره برای استفاده مشتریان فعال می‌شود.'}
          onClose={() => { if (!busy) setPendingAction(null) }}
        >
          <div className="tables-confirm-panel">
            <strong>{pendingAction.type === 'revoke_all'
              ? 'همه میزهای رستوران'
              : `میز ${getTableNumber(pendingAction.table)}`}</strong>
            <div className="tables-form__actions">
              <button type="button" className="tables-button tables-button--quiet" onClick={() => setPendingAction(null)} disabled={busy}>انصراف</button>
              <button
                type="button"
                className={`tables-button ${['revoke_all', 'revoke_qr', 'deactivate'].includes(pendingAction.type) ? 'tables-button--danger' : 'tables-button--primary'}`}
                onClick={runPendingAction}
                disabled={busy}
              >
                {busy ? 'در حال انجام...' : 'تأیید عملیات'}
              </button>
            </div>
          </div>
        </Modal>
      )}

      {resetTable && (
        <Modal
          title="بازنشانی کد دسترسی"
          description={`کد قبلی میز ${getTableNumber(resetTable)} جایگزین می‌شود. کد جدید فقط یک بار نمایش داده خواهد شد.`}
          onClose={() => { if (!busy) { setResetTable(null); setNewAccessCode(''); setResetError('') } }}
        >
          <form className="tables-form" onSubmit={handleResetCode}>
            <label className="tables-field">
              <span>کد دسترسی جدید</span>
              <input
                autoFocus
                inputMode="numeric"
                autoComplete="off"
                maxLength={6}
                value={newAccessCode}
                onChange={event => setNewAccessCode(event.target.value)}
                placeholder="شش رقم"
                required
              />
            </label>
            {resetError && <p className="tables-form__error" role="alert">{resetError}</p>}
            <footer className="tables-form__actions">
              <button type="button" className="tables-button tables-button--quiet" onClick={() => setResetTable(null)} disabled={busy}>انصراف</button>
              <button type="submit" className="tables-button tables-button--primary" disabled={busy}>{busy ? 'در حال بازنشانی...' : 'ثبت کد جدید'}</button>
            </footer>
          </form>
        </Modal>
      )}

      {result && <OneTimeResult result={result} onClose={closeResult} onCopy={copyValue} />}
    </section>
  )
}
