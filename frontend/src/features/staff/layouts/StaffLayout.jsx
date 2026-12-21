import { useEffect, useState } from 'react'
import { Link, Outlet, useLocation, useNavigate } from 'react-router'

import { getStaffProfile } from '../../authentication/services/authService.js'

export default function StaffLayout() {
  const navigate = useNavigate()
  const location = useLocation()

  const [profile, setProfile] = useState(null)
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    let active = true

    getStaffProfile()
      .then(data => {
        if (!active) return
        if (!['KITCHEN', 'SERVICE'].includes(data.staff_role)) {
          setError(data.staff_role === 'MANAGER'
            ? 'حساب مدیر به پنل مدیریت دسترسی دارد، نه پنل عملیاتی کارکنان.'
            : 'این حساب اجازه ورود به پنل کارکنان را ندارد.')
          return
        }
        setProfile(data)
      })
      .catch(err => {
        if (active) setError(err.message)
      })
      .finally(() => {
        if (active) setLoading(false)
      })

    return () => {
      active = false
    }
  }, [])

  useEffect(() => {
    if (!profile) return

    if (
      profile.staff_role === 'SERVICE' &&
      location.pathname === '/staff/orders'
    ) {
      navigate('/staff/service', { replace: true })
    }

    if (
      profile.staff_role === 'KITCHEN' &&
      location.pathname === '/staff/service'
    ) {
      navigate('/staff/orders', { replace: true })
    }
  }, [profile, location.pathname, navigate])

  if (loading) {
    return (
      <section className="workflow-page">
        <div className="workflow-empty">در حال بررسی دسترسی کارکنان...</div>
      </section>
    )
  }

  if (error || !profile) {
    return (
      <section className="workflow-page">
        <p className="workflow-error" role="alert">
          {error || 'دسترسی به پنل کارکنان امکان‌پذیر نیست.'}
        </p>
        {error.includes('مدیر') && <p><Link to="/management">ورود به پنل مدیریت</Link></p>}
        <Link to="/staff/login">ورود کارکنان</Link>
      </section>
    )
  }

  const fullName = [profile.first_name, profile.last_name]
    .filter(Boolean)
    .join(' ')

  return (
    <div className="staff-layout">
      <header className="staff-header">
        <strong>{fullName || 'پنل کارکنان'}</strong>
        <nav aria-label="ناوبری پرسنل">
          {profile.staff_role === 'KITCHEN' && <Link to="/staff/orders">آشپزخانه</Link>}
          {profile.staff_role === 'SERVICE' && <Link to="/staff/service">تحویل سفارش</Link>}
        </nav>
      </header>
      <main className="staff-main">
        <Outlet />
      </main>
    </div>
  )
}
