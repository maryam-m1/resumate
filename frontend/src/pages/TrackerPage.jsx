import { useState } from 'react'
import { Link } from 'react-router-dom'
import { api } from '../api.js'
import ApplicationForm from '../components/ApplicationForm.jsx'
import { ConfirmModal, ErrorNote, Loading } from '../components/ui.jsx'
import { formatDate, formatScore, statusColors, statuses } from '../format.js'
import { useToast } from '../toast.jsx'
import { useLoad } from '../useLoad.js'

function ApplicationCard({ item, onMove, onEdit, onDelete, onDragStart }) {
  return (
    <li className="sheet cursor-grab p-4 active:cursor-grabbing" draggable onDragStart={onDragStart}>
      <div className="flex items-start justify-between gap-2">
        <h3 className="min-w-0 break-words text-base">{item.title}</h3>
        {item.matchScore !== null && <span className="font-extrabold text-pen">{formatScore(item.matchScore)}</span>}
      </div>
      {item.company && <p className="text-sm text-quiet">{item.company}</p>}
      <dl className="mt-2 text-sm">
        {item.deadline && <div><dt className="inline text-quiet">Deadline </dt><dd className="inline">{formatDate(item.deadline)}</dd></div>}
        {item.appliedDate && <div><dt className="inline text-quiet">Applied </dt><dd className="inline">{formatDate(item.appliedDate)}</dd></div>}
      </dl>
      {item.notes && <p className="mt-2 line-clamp-3 whitespace-pre-line break-words text-sm">{item.notes}</p>}
      <select className="field mt-3 min-h-9 py-1 text-sm" aria-label={`Status of ${item.title}`} value={item.status} onChange={(event) => onMove(item, event.target.value)}>
        {statuses.map((status) => <option key={status}>{status}</option>)}
      </select>
      <div className="mt-3 flex flex-wrap gap-x-3 gap-y-1 text-sm">
        <button type="button" className="link" onClick={onEdit}>Edit</button>
        {item.reportId && <Link className="link" to={`/reports/${item.reportId}`}>Report</Link>}
        {item.link && <a className="link" href={item.link} target="_blank" rel="noreferrer">Job post</a>}
        <button type="button" className="link" onClick={onDelete}>Delete</button>
      </div>
    </li>
  )
}

export default function TrackerPage() {
  const { data: items, setData: setItems, error, reload } = useLoad('/applications')
  const [editing, setEditing] = useState(null)
  const [deleting, setDeleting] = useState(null)
  const [overStatus, setOverStatus] = useState(null)
  const showToast = useToast()

  if (error) return <ErrorNote onRetry={reload}>{error}</ErrorNote>
  if (!items) return <Loading text="Loading your tracker" />

  const replace = (id, value) => setItems((current) => current.map((item) => (item.id === id ? value : item)))

  const move = async (item, status) => {
    if (!item || item.status === status) return
    replace(item.id, { ...item, status })
    try {
      replace(item.id, await api.patch(`/applications/${item.id}`, { status }))
    } catch (failure) {
      replace(item.id, item)
      showToast(failure.message, 'error')
    }
  }

  const confirmDelete = async () => {
    try {
      await api.remove(`/applications/${deleting.id}`)
      setItems((current) => current.filter((item) => item.id !== deleting.id))
      showToast('Application deleted')
    } catch (failure) {
      showToast(failure.message, 'error')
    }
    setDeleting(null)
  }

  return (
    <>
      <div className="mb-6 flex flex-wrap items-end justify-between gap-4">
        <div>
          <h1>Tracker</h1>
          <p className="mt-1 text-quiet">Drag a job to another column, or change its status on the card.</p>
        </div>
        <button type="button" className="btn btn-main" onClick={() => setEditing({})}>Add a job</button>
      </div>
      <div className="flex gap-3 overflow-x-auto pb-4">
        {statuses.map((status) => {
          const column = items.filter((item) => item.status === status)
          return (
            <section
              key={status}
              aria-label={status}
              className={`min-h-80 min-w-44 flex-1 basis-0 rounded-[3px] border-t-4 p-2 ${overStatus === status ? 'bg-white' : 'bg-[#dbe1ef]'}`}
              style={{ borderColor: statusColors[status] }}
              onDragOver={(event) => {
                event.preventDefault()
                setOverStatus(status)
              }}
              onDragLeave={(event) => {
                if (!event.currentTarget.contains(event.relatedTarget)) setOverStatus(null)
              }}
              onDrop={(event) => {
                event.preventDefault()
                setOverStatus(null)
                const id = event.dataTransfer.getData('text/plain')
                move(items.find((item) => item.id === id), status)
              }}
            >
              <h2 className="flex justify-between px-2 pb-3 pt-1 text-base">{status}<span className="tabular-nums">{column.length}</span></h2>
              <ul className="grid gap-2">
                {column.map((item) => (
                  <ApplicationCard
                    key={item.id}
                    item={item}
                    onMove={move}
                    onEdit={() => setEditing(item)}
                    onDelete={() => setDeleting(item)}
                    onDragStart={(event) => event.dataTransfer.setData('text/plain', item.id)}
                  />
                ))}
              </ul>
            </section>
          )
        })}
      </div>
      {editing && (
        <ApplicationForm
          initial={editing}
          applicationId={editing.id}
          onClose={() => setEditing(null)}
          onSaved={() => {
            setEditing(null)
            reload()
          }}
        />
      )}
      {deleting && (
        <ConfirmModal
          title="Delete this application?"
          text={`${deleting.title} will be removed from your tracker.`}
          action="Delete application"
          onConfirm={confirmDelete}
          onClose={() => setDeleting(null)}
        />
      )}
    </>
  )
}
