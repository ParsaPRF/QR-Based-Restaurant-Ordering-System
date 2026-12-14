import { RouterProvider } from 'react-router/dom'

import { router } from './app/router/router.jsx'
import { CartProvider } from './features/cart/context/CartProvider.jsx'

export default function App() {
  return (
    <CartProvider>
      <RouterProvider router={router} />
    </CartProvider>
  )
}