import { createContext, useCallback, useContext, useState } from 'react'

const ToastContext = createContext(() => {})

export function ToastProvider({ children }) {
  const [toasts, setToasts] = useState([])

  const showToast = useCallback((text, kind = 'success') => {
    const id = crypto.randomUUID?.() || String(Math.random())
    setToasts((current) => [...current.slice(-2), { id, text, kind }])
    setTimeout(() => setToasts((current) => current.filter((toast) => toast.id !== id)), kind === 'error' ? 7000 : 3500)
  }, [])

  return (
    <ToastContext.Provider value={showToast}>
      {children}
      <div className="fixed inset-x-4 top-4 z-50 flex flex-col items-center gap-2 lg:items-end pointer-events-none" aria-live="polite">
        {toasts.map((toast) => (
          <div
            key={toast.id}
            className={`max-w-xl rounded-md px-4 py-3 font-medium text-white ${toast.kind === 'error' ? 'bg-pen' : 'bg-ink-deep'}`}
          >
            {toast.text}
          </div>
        ))}
      </div>
    </ToastContext.Provider>
  )
}

export const useToast = () => useContext(ToastContext)
