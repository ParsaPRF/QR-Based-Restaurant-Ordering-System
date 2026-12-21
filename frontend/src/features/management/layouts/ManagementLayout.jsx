import { useEffect, useState } from 'react'
import { Link, NavLink, Outlet, useNavigate } from 'react-router'
import { getStaffProfile } from '../../authentication/services/authService.js'
import './management.css'

const navigation = [
  { to: '/management', label: 'داشبورد', end: true },
  { to: '/management/catalog', label: 'مدیریت منو' },
  { to: '/management/tables', label: 'مدیریت میزها' },
  { to: '/management/staff', label: 'مدیریت پرسنل' },
  { to: '/management/settings', label: 'تنظیمات' },
]

export default function ManagementLayout() {
  const navigate = useNavigate()
  const [profile, setProfile] = useState(null)
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    let active = true

    getStaffProfile()
      .then(data => {
        if (!active) return
        if (data.staff_role !== 'MANAGER') {
          setError('این بخش فقط برای مدیر رستوران در دسترس است.')
          return
        }
        setProfile(data)
      })
      .catch(err => {
        if (!active) return
        if (err.status === 401) {
          navigate('/management/login', { replace: true })
          return
        }
        setError(err.status === 403
          ? 'این حساب مجوز مدیریت رستوران را ندارد.'
          : err.message || 'بررسی دسترسی با خطا مواجه شد.')
      })
      .finally(() => {
        if (active) setLoading(false)
      })

    return () => {
      active = false
    }
  }, [navigate])

  if (loading) {
    return <div className="management-auth-state">در حال بررسی دسترسی مدیر...</div>
  }

  if (!profile) {
    return (
      <section className="management-auth-state management-auth-state--error">
        <h1>دسترسی امکان‌پذیر نیست</h1>
        <p role="alert">{error || 'حساب مدیر تأیید نشد.'}</p>
        <div className="management-auth-actions">
          <Link to="/management/login">ورود مدیر</Link>
          <Link to="/">بازگشت به منوی اصلی</Link>
        </div>
      </section>
    )
  }

  const fullName = [profile.first_name, profile.last_name].filter(Boolean).join(' ')

  return (
    <div className="management-layout">
      <aside className="management-sidebar">
        <Link className="management-brand" to="/management">
          <span className="management-brand__mark">G</span>
          <span>
            <strong>GAIA ROOTS</strong>
            <small>MANAGEMENT</small>
          </span>
        </Link>

        <div className="management-sidebar__profile">
          <span className="management-avatar" aria-hidden="true">
            {(profile.first_name || 'م').slice(0, 1)}
          </span>
          <span>
            <strong>{fullName || 'مدیر رستوران'}</strong>
            <small>مدیر رستوران</small>
          </span>
        </div>

        <nav className="management-navigation" aria-label="ناوبری مدیریت">
          {navigation.map(item => (
            <NavLink
              key={item.to}
              to={item.to}
              end={item.end}
              className={({ isActive }) => isActive ? 'is-active' : ''}
            >
              {item.label}
            </NavLink>
          ))}
        </nav>

        <Link className="management-sidebar__back" to="/">مشاهده منوی مشتری</Link>
      </aside>

      <div className="management-workspace">
        <header className="management-topbar">
          <span>پنل مدیریت رستوران</span>
          <span className="management-topbar__role">MANAGER</span>
        </header>
        <main className="management-main">
          <Outlet />
        </main>
      </div>
    </div>
  )
}
