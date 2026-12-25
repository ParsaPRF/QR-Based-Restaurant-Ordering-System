import CartPage from '../../features/cart/pages/CartPage.jsx'
import { Navigate, createBrowserRouter } from 'react-router'

import RootLayout from '../layouts/RootLayout.jsx'
import CustomerLayout from '../../features/customer/layouts/CustomerLayout.jsx'
import MenuItemDetailsPage from '../../features/catalog/pages/MenuItemDetailsPage.jsx'
import MenuPage from '../../features/catalog/pages/MenuPage.jsx'
import AboutUsPage from '../../features/restaurant/pages/AboutUsPage.jsx'

import TableIdentificationPage from '../../features/customer/pages/TableIdentificationPage.jsx'
import LoginPage from '../../features/authentication/pages/LoginPage.jsx'
import OrderHistoryPage from '../../features/orders/pages/OrderHistoryPage.jsx'
import OrderDetailPage from '../../features/orders/pages/OrderDetailPage.jsx'
import CheckoutPage from '../../features/checkout/pages/CheckoutPage.jsx'
import QrEntryPage from '../../features/customer/pages/QrEntryPage.jsx'

const orderingRoutes = import.meta.env.VITE_TERMINAL_DEMO === 'true' ? [
  { path: 'cart', Component: CartPage },
  { path: 'table', Component: TableIdentificationPage },
  { path: 'login', Component: LoginPage },
  { path: 'orders', Component: OrderHistoryPage },
  { path: 'orders/:orderId', Component: OrderDetailPage },
  { path: 'checkout', Component: CheckoutPage },
  { path: 'q/:qrToken', Component: QrEntryPage },
] : []

export const router = createBrowserRouter([{
  path: '/',
  Component: RootLayout,
  children: [{
    Component: CustomerLayout,
    children: [
      { index: true, Component: MenuPage },
      { path: 'about', Component: AboutUsPage },
      ...orderingRoutes,
      { path: 'items/:itemId', Component: MenuItemDetailsPage },
      { path: '*', element: <Navigate to="/" replace /> },
    ],
  }],
}])
