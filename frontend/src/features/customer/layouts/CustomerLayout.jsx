import { Link, Outlet } from 'react-router'

export default function CustomerLayout() {
  return (
    <div className="customer-layout">
      <header className="customer-header">
        <Link to="/" className="customer-brand">رستوران QR</Link>
        <nav className="customer-nav" aria-label="ناوبری مشتری">
          <Link to="/">منو</Link>
          <Link to="/cart">سبد خرید</Link>
          <Link to="/orders">سفارش‌ها</Link>
        </nav>
      </header>
      <main className="customer-main"><Outlet /></main>
    </div>
  )
}
