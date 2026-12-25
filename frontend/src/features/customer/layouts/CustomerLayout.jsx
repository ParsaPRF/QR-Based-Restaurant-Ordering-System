import {
  House,
  ReceiptText,
  Search,
  ShoppingBag,
  Utensils,
} from 'lucide-react'
import { Link, useLocation, Outlet } from 'react-router'

import ThemeToggle from './ThemeToggle.jsx'
import { useCart } from '../../cart/context/useCart.js'

export default function CustomerLayout() {
  const terminal = import.meta.env.VITE_TERMINAL_DEMO === 'true'
  const demo = terminal || import.meta.env.VITE_MENU_ONLY === 'true'
  const { itemCount } = useCart()
  const { pathname, hash } = useLocation()
  const isDetailsPage = pathname.startsWith('/items/')
  const isHomeActive = pathname === '/' && !hash
  const isMenuActive = pathname === '/' && hash === '#menuSection'
  const isCartActive = pathname === '/cart'
  const isOrdersActive = pathname.startsWith('/orders')

  return (
    <div
      className={`customer-layout vegan-device ${
        isDetailsPage ? 'vegan-device--details' : ''
      }`}
    >
      <header className="customer-header vegan-topbar">
        <Link to="/" className="customer-brand vegan-brand">
          <img
            className="gaia-brand-image"
            src="/images/gaia-mask.webp"
            alt=""
            aria-hidden="true"
            width="48"
            height="40"
          />
          <span className="vegan-brand__copy">
            <strong>GAIA ROOTS</strong>
            <small lang={demo ? "fa" : "en"}>{demo ? 'منوی نمایشی' : 'GOOD FOOD. DEEPER ROOTS.'}</small>
          </span>
        </Link>

        <div className="vegan-top-actions">
          <Link
            to="/about"
            className="customer-about-link"
            aria-label="درباره ما"
          >
            درباره ما
          </Link>
          <Link
            to="/#menu-search"
            className="vegan-icon-button"
            aria-label="جست‌وجو در منو"
          >
            <Search size={19} />
          </Link>
          <ThemeToggle />
          {!demo && (
          <Link
            to="/cart"
            className="vegan-icon-button vegan-icon-button--cart"
            aria-label={`سبد خرید، ${itemCount} قلم`}
          >
            <ShoppingBag size={19} />
            {itemCount > 0 && (
              <span className="vegan-cart-count">{itemCount}</span>
            )}
          </Link>
          )}
        </div>
      </header>
      <main
        className={`customer-main vegan-main ${
          isDetailsPage ? 'vegan-main--details' : ''
        }`}
      >
        <Outlet />
      </main>
      <nav
        style={demo && !terminal ? { gridTemplateColumns: "1fr 1fr" } : undefined}
        className={`vegan-bottom-nav ${
          isDetailsPage ? 'vegan-bottom-nav--flow' : ''
        }`}
        aria-label="ناوبری اصلی"
      >
        <Link
          to="/"
          className={`vegan-nav-item ${isHomeActive ? 'is-active' : ''}`}
          aria-current={isHomeActive ? 'page' : undefined}
        >
          <House size={20} />
          <span>خانه</span>
        </Link>
        <Link
          to="/#menuSection"
          className={`vegan-nav-item ${isMenuActive ? 'is-active' : ''}`}
          aria-current={isMenuActive ? 'page' : undefined}
        >
          <Utensils size={20} />
          <span>منو</span>
        </Link>
        {(!demo || terminal) && <>
        <Link
          to="/cart"
          className={`vegan-nav-item ${isCartActive ? 'is-active' : ''}`}
          aria-current={isCartActive ? 'page' : undefined}
        >
          <ShoppingBag size={20} />
          <span>سبد خرید{itemCount > 0 && ` (${itemCount.toLocaleString('fa-IR')})`}</span>
        </Link>
        <Link
          to="/orders"
          className={`vegan-nav-item ${isOrdersActive ? 'is-active' : ''}`}
          aria-current={isOrdersActive ? 'page' : undefined}
        >
          <ReceiptText size={20} />
          <span>سفارش‌ها</span>
        </Link>
        </>}
      </nav>
    </div>
  )
}
