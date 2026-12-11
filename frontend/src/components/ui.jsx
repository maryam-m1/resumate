import { useEffect, useId, useRef } from 'react'

export function Loading({ text = 'Loading' }) {
  return <p className="p-8 text-quiet" role="status">{text}…</p>
}

export function ErrorNote({ children, onRetry }) {
  if (!children) return null
  return (
    <div className="rounded-md border border-pen bg-pen-tint px-4 py-3 text-pen" role="alert">
      {children}
      {onRetry && <button type="button" className="link ml-3" onClick={onRetry}>Try again</button>}
    </div>
  )
}

export function Field({ label, hint, children, className = '' }) {
  const id = useId()
  return (
    <div className={className}>
      <label className="label" htmlFor={id}>{label}</label>
      {children({ id })}
      {hint && <p className="mt-1 text-sm text-quiet">{hint}</p>}
    </div>
  )
}

export function TextField({ label, hint, className, onChange, ...props }) {
  return (
    <Field label={label} hint={hint} className={className}>
      {({ id }) => <input id={id} className="field" onChange={(event) => onChange(event.target.value)} {...props} />}
    </Field>
  )
}

export function SelectField({ label, hint, className, onChange, options, ...props }) {
  return (
    <Field label={label} hint={hint} className={className}>
      {({ id }) => (
        <select id={id} className="field" onChange={(event) => onChange(event.target.value)} {...props}>
          {options.map(([value, text]) => <option key={value} value={value}>{text}</option>)}
        </select>
      )}
    </Field>
  )
}

export function Modal({ title, onClose, children }) {
  const ref = useRef(null)
  const titleId = useId()

  useEffect(() => {
    const dialog = ref.current
    if (!dialog.open) dialog.showModal()
  }, [])

  return (
    <dialog
      ref={ref}
      aria-labelledby={titleId}
      className="sheet m-auto w-[min(34rem,calc(100vw-2rem))] p-6 text-text"
      onCancel={(event) => {
        event.preventDefault()
        onClose()
      }}
    >
      <h2 id={titleId} className="mb-4">{title}</h2>
      {children}
    </dialog>
  )
}

export function ConfirmModal({ title, text, action, onConfirm, onClose, isBusy }) {
  return (
    <Modal title={title} onClose={onClose}>
      <p>{text}</p>
      <div className="mt-6 flex flex-wrap justify-end gap-3">
        <button type="button" className="btn" onClick={onClose}>Cancel</button>
        <button type="button" className="btn btn-danger" disabled={isBusy} onClick={onConfirm}>{action}</button>
      </div>
    </Modal>
  )
}

export function Tabs({ tabs, active, onChange, label }) {
  const refs = useRef({})
  const onKeyDown = (event) => {
    const step = { ArrowRight: 1, ArrowLeft: -1 }[event.key]
    if (!step) return
    const index = tabs.findIndex(([id]) => id === active)
    const next = tabs[(index + step + tabs.length) % tabs.length][0]
    onChange(next)
    refs.current[next]?.focus()
  }
  return (
    <div role="tablist" aria-label={label} className="flex gap-1 overflow-x-auto" onKeyDown={onKeyDown}>
      {tabs.map(([id, text]) => (
        <button
          key={id}
          ref={(node) => { refs.current[id] = node }}
          type="button"
          role="tab"
          id={`tab-${id}`}
          aria-selected={active === id}
          aria-controls={`panel-${id}`}
          tabIndex={active === id ? 0 : -1}
          onClick={() => onChange(id)}
          className={`whitespace-nowrap rounded-t-[3px] border border-b-0 px-4 py-2.5 font-semibold -outline-offset-4 ${
            active === id ? 'border-rule bg-white text-ink' : 'border-transparent text-quiet hover:text-ink'
          }`}
        >
          {text}
        </button>
      ))}
    </div>
  )
}

export function TabPanel({ id, children, className = '' }) {
  return <div role="tabpanel" id={`panel-${id}`} aria-labelledby={`tab-${id}`} className={className}>{children}</div>
}
