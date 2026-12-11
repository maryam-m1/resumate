import { NavLink } from 'react-router-dom'
import { useAuth } from '../auth.jsx'

const links = [
  ['/', 'Dashboard'],
  ['/resume', 'My resume'],
  ['/match', 'Match a job'],
  ['/reports', 'Reports'],
  ['/tracker', 'Tracker'],
]

export function Logo({ className = '' }) {
  return (
    <span className={`inline-flex items-center gap-2 text-xl font-extrabold tracking-tight ${className}`}>
      <svg viewBox="0 0 24 24" className="size-6" fill="none" stroke="currentColor" strokeWidth="3" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
        <path d="M4 13.500c2.200 1.500 3.800 3.500 5 6C11 13.500 14.500 8 20.500 3.500" />
      </svg>
      RESUMATE
    </span>
  )
}

export default function Layout({ children }) {
  const { user, logout } = useAuth()

  return (
    <div className="lg:flex">
      <a href="#main" className="btn sr-only focus:not-sr-only focus:fixed focus:left-3 focus:top-3 focus:z-50">Skip to content</a>
      <header className="bg-ink text-white lg:sticky lg:top-0 lg:flex lg:h-screen lg:w-60 lg:shrink-0 lg:flex-col">
        <div className="flex items-center justify-between px-5 pb-2 pt-4 lg:pb-8 lg:pt-7">
          <Logo />
          <button type="button" className="font-semibold text-white/85 hover:text-white lg:hidden" onClick={logout}>Log out</button>
        </div>
        <nav aria-label="Main" className="flex gap-1 overflow-x-auto px-3 lg:flex-col lg:gap-0.5 lg:pr-0">
          {links.map(([path, text]) => (
            <NavLink
              key={path}
              to={path}
              end={path === '/'}
              className={({ isActive }) =>
                `whitespace-nowrap rounded-t-[4px] px-3.5 py-2.5 font-semibold -outline-offset-4 lg:rounded-l-[4px] lg:rounded-tr-none ${
                  isActive ? 'bg-desk text-ink' : 'text-white/85 hover:bg-white/10 hover:text-white'
                }`
              }
            >
              {text}
            </NavLink>
          ))}
        </nav>
        <div className="mt-auto hidden border-t border-white/20 px-5 py-5 lg:block">
          <p className="truncate font-semibold">{user.name}</p>
          <p className="truncate text-sm text-white/75">{user.email}</p>
          <button type="button" className="mt-3 font-semibold underline underline-offset-4 hover:decoration-2" onClick={logout}>Log out</button>
        </div>
      </header>
      <main id="main" className="min-w-0 flex-1 px-4 py-8 sm:px-8 lg:px-12 lg:py-10">
        <div className="mx-auto max-w-6xl">{children}</div>
      </main>
    </div>
  )
}
