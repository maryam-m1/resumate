import { useRef, useState } from 'react'
import { Link } from 'react-router-dom'
import { api } from '../api.js'
import ProfileEditor from '../components/ProfileEditor.jsx'
import { ConfirmModal, ErrorNote, Loading } from '../components/ui.jsx'
import { formatDate } from '../format.js'
import { useToast } from '../toast.jsx'
import { useLoad } from '../useLoad.js'

function UploadBox({ onUploaded, isFirst }) {
  const inputRef = useRef(null)
  const [isOver, setIsOver] = useState(false)
  const [isBusy, setIsBusy] = useState(false)
  const [error, setError] = useState('')

  const upload = async (file) => {
    if (!file || isBusy) return
    if (!file.name.toLowerCase().endsWith('.pdf')) {
      setError('Only PDF files are supported. Export your resume as a PDF and try again.')
      return
    }
    setIsBusy(true)
    setError('')
    const form = new FormData()
    form.append('file', file)
    try {
      await onUploaded(await api.post('/resumes', form))
    } catch (failure) {
      setError(failure.message)
    }
    setIsBusy(false)
  }

  return (
    <div className="mb-6">
      <div
        className={`sheet flex flex-wrap items-center justify-between gap-4 border-2 border-dashed p-6 ${isOver ? 'border-ink bg-tint' : ''}`}
        onDragOver={(event) => {
          event.preventDefault()
          setIsOver(true)
        }}
        onDragLeave={() => setIsOver(false)}
        onDrop={(event) => {
          event.preventDefault()
          setIsOver(false)
          upload(event.dataTransfer.files[0])
        }}
      >
        <div role="status">
          <h2>{isBusy ? 'Reading your resume…' : isFirst ? 'Drop your resume here' : 'Add another version'}</h2>
          <p className="mt-1 text-quiet">{isBusy ? 'This takes a few seconds.' : 'Text-based PDF, up to 5 MB. The PDF itself is not stored.'}</p>
        </div>
        <button type="button" className={`btn ${isFirst ? 'btn-main' : ''}`} disabled={isBusy} onClick={() => inputRef.current.click()}>Choose PDF</button>
        <input
          ref={inputRef}
          type="file"
          accept="application/pdf,.pdf"
          aria-label="Resume PDF"
          className="hidden"
          onChange={(event) => {
            upload(event.target.files[0])
            event.target.value = ''
          }}
        />
      </div>
      {error && <div className="mt-3"><ErrorNote>{error}</ErrorNote></div>}
    </div>
  )
}

export default function ResumePage() {
  const { data: resumes, error, reload } = useLoad('/resumes')
  const [selectedId, setSelectedId] = useState(null)
  const [isBusy, setIsBusy] = useState(false)
  const [isDeleting, setIsDeleting] = useState(false)
  const showToast = useToast()

  if (error) return <ErrorNote onRetry={reload}>{error}</ErrorNote>
  if (!resumes) return <Loading text="Loading your resume" />

  const selected = resumes.find((item) => item.id === selectedId) || resumes.find((item) => item.isActive) || resumes[0]

  const run = async (action, message) => {
    setIsBusy(true)
    try {
      await action()
      await reload()
      showToast(message)
      return true
    } catch (failure) {
      showToast(failure.message, 'error')
      return false
    } finally {
      setIsBusy(false)
    }
  }

  return (
    <>
      <h1 className="mb-2">My resume</h1>
      <p className="mb-6 max-w-2xl text-quiet">Check what was read from your PDF and correct anything that is wrong before you match it to a job.</p>
      <UploadBox
        isFirst={!resumes.length}
        onUploaded={async (resume) => {
          await reload()
          setSelectedId(resume.id)
          showToast('Resume read. Check the details below')
        }}
      />
      {selected && (
        <>
          <div className="mb-4 flex flex-wrap items-center gap-3">
            {resumes.length > 1 ? (
              <select className="field max-w-72" aria-label="Resume version" value={selected.id} onChange={(event) => setSelectedId(event.target.value)}>
                {resumes.map((item) => <option key={item.id} value={item.id}>{item.label}{item.isActive ? ' (in use)' : ''}</option>)}
              </select>
            ) : <h2>{selected.label}</h2>}
            <span className="text-quiet">Uploaded {formatDate(selected.createdAt)}</span>
            <span className="ml-auto flex flex-wrap gap-2">
              {!selected.isActive && (
                <button type="button" className="btn btn-small" disabled={isBusy} onClick={() => run(() => api.post(`/resumes/${selected.id}/activate`), 'This version is now in use')}>Use for matching</button>
              )}
              <button type="button" className="btn btn-small btn-danger" onClick={() => setIsDeleting(true)}>Delete</button>
              <Link className="btn btn-small btn-main" to="/match">Match a job</Link>
            </span>
          </div>
          <ProfileEditor
            key={selected.id}
            parsed={selected.parsed}
            isBusy={isBusy}
            onSave={(parsed) => run(() => api.put(`/resumes/${selected.id}`, { parsed }), 'Corrections saved')}
          />
        </>
      )}
      {isDeleting && (
        <ConfirmModal
          title="Delete this resume?"
          text="Reports you already made stay, but you will not be able to write new cover letters for them."
          action="Delete resume"
          isBusy={isBusy}
          onClose={() => setIsDeleting(false)}
          onConfirm={async () => {
            await run(() => api.remove(`/resumes/${selected.id}`), 'Resume deleted')
            setSelectedId(null)
            setIsDeleting(false)
          }}
        />
      )}
    </>
  )
}
