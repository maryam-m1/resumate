import { useState } from 'react'
import { Link } from 'react-router-dom'
import { api } from '../api.js'
import { ConfirmModal, ErrorNote, Loading } from '../components/ui.jsx'
import { formatDate, formatScore } from '../format.js'
import { useToast } from '../toast.jsx'
import { useLoad } from '../useLoad.js'

export default function ReportsPage() {
  const { data: reports, error, reload } = useLoad('/matches')
  const [deleting, setDeleting] = useState(null)
  const showToast = useToast()

  if (error) return <ErrorNote onRetry={reload}>{error}</ErrorNote>
  if (!reports) return <Loading text="Loading your reports" />

  const confirmDelete = async () => {
    try {
      await api.remove(`/matches/${deleting.id}`)
      showToast('Report deleted')
      reload()
    } catch (failure) {
      showToast(failure.message, 'error')
    }
    setDeleting(null)
  }

  return (
    <>
      <div className="mb-6 flex flex-wrap items-end justify-between gap-4">
        <h1>Reports</h1>
        <Link className="btn btn-main" to="/match">Match a job</Link>
      </div>
      {reports.length === 0 && <p className="sheet p-7 text-quiet">No reports yet. Match a job to get your first one.</p>}
      {reports.length > 0 && (
        <ul className="sheet divide-y divide-rule">
          {reports.map((report) => (
            <li key={report.id} className="flex flex-wrap items-center gap-x-6 gap-y-2 px-5 py-4 sm:px-7">
              <span className="w-20 text-2xl font-extrabold text-pen">{formatScore(report.score)}</span>
              <div className="min-w-0 flex-1 basis-56">
                <Link className="link text-lg" to={`/reports/${report.id}`}>{report.title}</Link>
                <p className="text-sm text-quiet">{[report.company, report.resumeLabel, formatDate(report.createdAt)].filter(Boolean).join(', ')}</p>
              </div>
              <p className="flex gap-4 text-sm font-semibold">
                <span className="text-pass">{report.matched} matched</span>
                <span className="text-half">{report.partial} partial</span>
                <span className="text-pen">{report.missing} missing</span>
              </p>
              <button type="button" className="btn btn-small btn-danger" aria-label={`Delete report for ${report.title}`} onClick={() => setDeleting(report)}>Delete</button>
            </li>
          ))}
        </ul>
      )}
      {deleting && (
        <ConfirmModal
          title="Delete this report?"
          text={`The report, suggestions and cover letter for ${deleting.title} will be removed.`}
          action="Delete report"
          onConfirm={confirmDelete}
          onClose={() => setDeleting(null)}
        />
      )}
    </>
  )
}
