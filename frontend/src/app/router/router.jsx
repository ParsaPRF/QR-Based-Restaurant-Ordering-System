import { Navigate, createBrowserRouter } from 'react-router'

import RootLayout from '../layouts/RootLayout.jsx'
import NotFoundPage from '../pages/NotFoundPage.jsx'

import CustomerLayout from '../../features/customer/layouts/CustomerLayout.jsx'
import StaffLayout from '../../features/staff/layouts/StaffLayout.jsx'
import ManagementLayout from '../../features/management/layouts/ManagementLayout.jsx'
import MenuItemDetailsPage from '../../features/catalog/pages/MenuItemDetailsPage.jsx'
import MenuPage from '../../features/catalog/pages/MenuPage.jsx'
import AboutUsPage from '../../features/restaurant/pages/AboutUsPage.jsx'
import LoginPage from '../../features/authentication/pages/LoginPage.jsx'
import QrEntryPage from '../../features/customer/pages/QrEntryPage.jsx'
import TableIdentificationPage from '../../features/customer/pages/TableIdentificationPage.jsx'
import CartPage from '../../features/cart/pages/CartPage.jsx'
import CheckoutPage from '../../features/checkout/pages/CheckoutPage.jsx'
import OrderHistoryPage from '../../features/orders/pages/OrderHistoryPage.jsx'
import OrderDetailPage from '../../features/orders/pages/OrderDetailPage.jsx'
import PaymentResultPage from '../../features/orders/pages/PaymentResultPage.jsx'
import KitchenOrdersPage from '../../features/orders/pages/KitchenOrdersPage.jsx'
import StaffLoginPage from '../../features/staff/pages/StaffLoginPage.jsx'
import PlaceholderPage from '../../shared/components/PlaceholderPage.jsx'
import ServiceOrdersPage from '../../features/staff/pages/ServiceOrdersPage.jsx'

export const router = createBrowserRouter([
  {
    path: '/',
    Component: RootLayout,
    children: [
      { path: 'q/:qrToken', Component: QrEntryPage },
      { path: 'login', Component: LoginPage },
      { path: 'staff/login', Component: StaffLoginPage },
      {
        Component: CustomerLayout,
        children: [
          { index: true, Component: MenuPage },
          { path: 'about', Component: AboutUsPage },
          { path: 'menu', element: <Navigate to="/" replace /> },
          { path: 'items/:itemId', Component: MenuItemDetailsPage },
          { path: 'cart', Component: CartPage },
          { path: 'checkout', Component: CheckoutPage },
          { path: 'table', Component: TableIdentificationPage },
          { path: 'orders', Component: OrderHistoryPage },
          { path: 'orders/:orderId', Component: OrderDetailPage },
          { path: 'payment/result', Component: PaymentResultPage },
        ],
      },
      {
        path: 'staff',
        Component: StaffLayout,
        children: [
          { index: true, element: <Navigate to="orders" replace /> },
          { path: 'orders', Component: KitchenOrdersPage },
          { path: 'service', Component: ServiceOrdersPage },
        ],
      },
      {
        path: 'management/login',
        element: <PlaceholderPage title="ورود مدیر" description="برای مدیریت از Django Admin استفاده کن." />,
      },
      {
        path: 'management',
        Component: ManagementLayout,
        children: [
          { index: true, element: <PlaceholderPage title="مدیریت رستوران" description="مدیریت کامل از Django Admin انجام می‌شود." /> },
          { path: 'catalog', element: <PlaceholderPage title="مدیریت منو" description="برای مدیریت غذاها و افزودنی‌ها از Django Admin استفاده کن." /> },
          { path: 'tables', element: <PlaceholderPage title="مدیریت میزها" description="برای مدیریت میزها و QR از Django Admin استفاده کن." /> },
          { path: 'staff', element: <PlaceholderPage title="مدیریت پرسنل" description="حساب کارکنان را در Django Admin مدیریت کن." /> },
          { path: 'settings', element: <PlaceholderPage title="تنظیمات رستوران" description="تنظیمات ساعات کاری در Django Admin قرار دارد." /> },
        ],
      },
      { path: '*', Component: NotFoundPage },
    ],
  },
])
