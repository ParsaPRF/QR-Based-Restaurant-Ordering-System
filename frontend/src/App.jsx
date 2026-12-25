import { RouterProvider } from 'react-router/dom'

const { router } = import.meta.env.VITE_MENU_ONLY === 'true' || import.meta.env.VITE_TERMINAL_DEMO === 'true'
  ? await import('./app/router/menuRouter.jsx')
  : await import('./app/router/router.jsx')
import { CartProvider } from './features/cart/context/CartProvider.jsx'

export default function App() {
  return (
    <CartProvider>
      <RouterProvider router={router} />
    </CartProvider>
  )
}