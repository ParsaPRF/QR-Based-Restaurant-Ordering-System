import { Link, Outlet } from 'react-router'

export default function StaffLayout() {
  return (
    <div className="staff-layout">
      <header className="staff-header">
        <Link to="/staff/orders">
          پنل پرسنل
        </Link>
      </header>

      <nav aria-label="ناوبری پرسنل">
        <Link to="/staff/orders">
          سفارش‌های فعال
        </Link>
      </nav>

      <main className="staff-main">
        <Outlet />
      </main>
    </div>
  )
}