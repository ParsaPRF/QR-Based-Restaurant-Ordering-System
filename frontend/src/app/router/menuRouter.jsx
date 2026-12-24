import { Navigate, createBrowserRouter } from 'react-router'

import RootLayout from '../layouts/RootLayout.jsx'
import CustomerLayout from '../../features/customer/layouts/CustomerLayout.jsx'
import MenuItemDetailsPage from '../../features/catalog/pages/MenuItemDetailsPage.jsx'
import MenuPage from '../../features/catalog/pages/MenuPage.jsx'
import AboutUsPage from '../../features/restaurant/pages/AboutUsPage.jsx'

export const router = createBrowserRouter([{
  path: '/',
  Component: RootLayout,
  children: [{
    Component: CustomerLayout,
    children: [
      { index: true, Component: MenuPage },
      { path: 'about', Component: AboutUsPage },
      { path: 'items/:itemId', Component: MenuItemDetailsPage },
      { path: '*', element: <Navigate to="/" replace /> },
    ],
  }],
}])
