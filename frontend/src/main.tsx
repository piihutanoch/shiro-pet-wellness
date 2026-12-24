import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import { BrowserRouter } from 'react-router'
import App from './App.tsx'
import './index.css'

createRoot(document.getElementById('root')!).render(
  <StrictMode>
    {/* BrowserRouter keeps the URL in sync with what is on screen. */}
    <BrowserRouter>
      <App />
    </BrowserRouter>
  </StrictMode>,
)