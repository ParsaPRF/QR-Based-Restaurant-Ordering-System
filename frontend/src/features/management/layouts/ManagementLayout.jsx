import { Link, Outlet } from 'react-router'

export default function ManagementLayout() {
  return (
    <div className="management-layout">
      <header className="management-header">
        <Link to="/management">
          پنل مدیریت رستوران
        </Link>
      </header>

      <nav aria-label="ناوبری مدیریت">
        <Link to="/management">داشبورد</Link>
        <Link to="/management/catalog">مدیریت منو</Link>
        <Link to="/management/tables">مدیریت میزها</Link>
        <Link to="/management/staff">مدیریت پرسنل</Link>
        <Link to="/management/settings">تنظیمات</Link>
      </nav>

      <main className="management-main">
        <Outlet />
      </main>
    </div>
  )
}