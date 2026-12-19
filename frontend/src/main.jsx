import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'

import './index.css'
import './styles/vegan-theme.css'
import './styles/gaia-brand.css'
import './styles/vegan-order-flow.css'
import './styles/ingredient-accordion.css'
import App from './App.jsx'

createRoot(document.getElementById('root')).render(
  <StrictMode>
    <App />
  </StrictMode>,
)

