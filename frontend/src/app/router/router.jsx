import { Navigate, createBrowserRouter } from 'react-router'

import RootLayout from '../layouts/RootLayout.jsx'

import CustomerLayout from '../../features/customer/layouts/CustomerLayout.jsx'
import StaffLayout from '../../features/staff/layouts/StaffLayout.jsx'
import ManagementLayout from '../../features/management/layouts/ManagementLayout.jsx'

import MenuItemDetailsPage from '../../features/catalog/pages/MenuItemDetailsPage.jsx'

import LoginPage from '../../features/authentication/pages/LoginPage.jsx'
import QrEntryPage from '../../features/customer/pages/QrEntryPage.jsx'

import MenuPage from '../../features/catalog/pages/MenuPage.jsx'
import CartPage from '../../features/cart/pages/CartPage.jsx'
import CheckoutPage from '../../features/checkout/pages/CheckoutPage.jsx'

import PlaceholderPage from '../../shared/components/PlaceholderPage.jsx'
import NotFoundPage from '../pages/NotFoundPage.jsx'

import TableIdentificationPage from '../../features/customer/pages/TableIdentificationPage.jsx'

export const router = createBrowserRouter([
  {
    path: '/',
    Component: RootLayout,
    children: [
      // QR entry
      {
        path: 'q/:qrToken',
        Component: QrEntryPage,
      },

      // Customer login
      {
        path: 'login',
        Component: LoginPage,
      },

      // Customer application
      {
        Component: CustomerLayout,
        children: [
          {
            index: true,
            Component: MenuPage,
          },
          {
            path: 'menu',
            element: <Navigate to="/" replace />,
          },
          {
            path: 'items/:itemId',
            Component: MenuItemDetailsPage,
          },
          {
            path: 'cart',
            Component: CartPage,
          },
          {
            path: 'checkout',
            Component: CheckoutPage,
          },
          {
          path: 'table',
          Component: TableIdentificationPage,
          },
        ],
      },

      // Staff login
      {
        path: 'staff/login',
        element: (
          <PlaceholderPage
            title="ورود پرسنل"
            description="صفحه احراز هویت پرسنل."
          />
        ),
      },

      // Staff application
      {
        path: 'staff',
        Component: StaffLayout,
        children: [
          {
            index: true,
            element: <Navigate to="/staff/orders" replace />,
          },
          {
            path: 'orders',
            element: (
              <PlaceholderPage
                title="سفارش‌های فعال"
                description="مدیریت سفارش‌های در حال انجام."
              />
            ),
          },
          {
            path: 'orders/:orderId',
            element: (
              <PlaceholderPage
                title="جزئیات سفارش"
                description="مشاهده و مدیریت آیتم‌های سفارش."
              />
            ),
          },
        ],
      },

      // Management login
      {
        path: 'management/login',
        element: (
          <PlaceholderPage
            title="ورود مدیر"
            description="صفحه احراز هویت مدیر رستوران."
          />
        ),
      },

      // Management application
      {
        path: 'management',
        Component: ManagementLayout,
        children: [
          {
            index: true,
            element: (
              <PlaceholderPage
                title="داشبورد مدیریت"
                description="نمای کلی وضعیت رستوران."
              />
            ),
          },
          {
            path: 'catalog',
            element: (
              <PlaceholderPage
                title="مدیریت منو"
                description="مدیریت غذاها، دسته‌بندی‌ها و افزودنی‌ها."
              />
            ),
          },
          {
            path: 'tables',
            element: (
              <PlaceholderPage
                title="مدیریت میزها"
                description="مدیریت میزها و کدهای QR."
              />
            ),
          },
          {
            path: 'staff',
            element: (
              <PlaceholderPage
                title="مدیریت پرسنل"
                description="مدیریت حساب‌های پرسنل رستوران."
              />
            ),
          },
          {
            path: 'settings',
            element: (
              <PlaceholderPage
                title="تنظیمات رستوران"
                description="مدیریت تنظیمات عمومی رستوران."
              />
            ),
          },
        ],
      },

      // 404
      {
        path: '*',
        Component: NotFoundPage,
      },
    ],
  },
])