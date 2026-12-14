import { Link, Outlet } from 'react-router'

export default function StaffLayout() {
  return (
    <div className="staff-layout">
      <header className="staff-header">
        <Link to="/staff/orders">پنل آشپزخانه</Link>
        <nav aria-label="ناوبری پرسنل">
          <Link to="/staff/login">ورود کارکنان</Link>
        </nav>
      </header>
      <main className="staff-main"><Outlet /></main>
    </div>
  )
}
