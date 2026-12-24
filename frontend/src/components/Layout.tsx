import { NavLink, Outlet } from 'react-router'
import BackendStatus from './BackendStatus'
const links = [
  { to: '/dashboard', label: 'Dashboard' },
  { to: '/login', label: 'Log in' },
  { to: '/signup', label: 'Sign up' },
  // Your part (Week 1): add { to: '/feed', label: 'Feed' } once FeedPage exists.
]
// The frame shared by every page: header + nav + backend status + the page itself.
export default function Layout() {
  return (
    <div className="min-h-screen bg-stone-50 text-stone-900">
      <header className="border-b border-stone-200 bg-white">
        <nav className="mx-auto flex max-w-4xl items-center gap-6 px-4 py-3">
          <span className="text-lg font-semibold">Shiro</span>
          {links.map((link) => (
            <NavLink
              key={link.to}
              to={link.to}
              className={({ isActive }) =>
                isActive ? 'font-medium text-emerald-700' : 'text-stone-600 hover:text-stone-900'
              }
            >
              {link.label}
            </NavLink>
          ))}
        </nav>
      </header>
      <main className="mx-auto max-w-4xl space-y-6 px-4 py-6">
        <BackendStatus />
        {/* <Outlet /> is replaced by whichever child route matches the URL. */}
        <Outlet />
      </main>
    </div>
  )
}