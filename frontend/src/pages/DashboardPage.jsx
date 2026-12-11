import { Link } from 'react-router-dom'
import { useAuth } from '../auth.jsx'
import { ErrorNote, Loading } from '../components/ui.jsx'
import { CircledScore } from '../components/PenMarks.jsx'
import { formatDate, formatScore, statusColors, statuses } from '../format.js'
import { useLoad } from '../useLoad.js'

function NextStep({ data }) {
  const step = !data.resumeCount
    ? ['Start with your resume', 'Upload a PDF and check that everything was read correctly.', '/resume', 'Upload resume']
    : !data.reportCount
      ? ['Now match it to a job', 'Paste a job post to see your score and what is missing.', '/match', 'Match a job']
      : !data.totalApplications
        ? ['Track your first application', 'Open a report and save the job to your tracker.', '/reports', 'Open reports']
        : null
  if (!step) return null
  const [title, text, path, action] = step
  return (
    <section className="sheet mb-6 flex flex-wrap items-center justify-between gap-4 border-ink p-6">
      <div>
        <h2>{title}</h2>
        <p className="mt-1 text-quiet">{text}</p>
      </div>
      <Link className="btn btn-main" to={path}>{action}</Link>
    </section>
  )
}

function StatusBreakdown({ breakdown }) {
  const most = Math.max(1, ...Object.values(breakdown))
  return (
    <dl className="grid gap-3">
      {statuses.map((status) => (
        <div key={status} className="grid grid-cols-[5.5rem_1fr_2rem] items-center gap-3">
          <dt>{status}</dt>
          <div className="h-5 bg-tint" aria-hidden="true">
            <div className="h-full rounded-r-[3px]" style={{ width: `${(breakdown[status] / most) * 100}%`, background: statusColors[status] }} />
          </div>
          <dd className="text-right font-bold tabular-nums text-ink">{breakdown[status]}</dd>
        </div>
      ))}
    </dl>
  )
}

export default function DashboardPage() {
  const { user } = useAuth()
  const { data, error, reload } = useLoad('/dashboard')

  if (error) return <ErrorNote onRetry={reload}>{error}</ErrorNote>
  if (!data) return <Loading text="Loading your dashboard" />

  return (
    <>
      <div className="mb-7 flex flex-wrap items-end justify-between gap-4">
        <h1>Hello, {user.name.split(' ')[0]}</h1>
        {data.reportCount > 0 && <Link className="btn btn-main" to="/match">Match a job</Link>}
      </div>
      <NextStep data={data} />

      <section className="sheet grid md:grid-cols-[auto_auto_1fr]">
        <div className="border-b border-rule p-6 md:border-b-0 md:border-r">
          <h2 className="text-base">Average match score</h2>
          <div className="mt-4">
            {data.averageMatchScore === null
              ? <p className="max-w-40 text-quiet">Save a matched job to see this.</p>
              : <CircledScore score={formatScore(data.averageMatchScore)} size="small" />}
          </div>
        </div>
        <div className="border-b border-rule p-6 md:border-b-0 md:border-r">
          <h2 className="text-base">Total applications</h2>
          <p className="mt-4 text-5xl font-extrabold tabular-nums text-ink">{data.totalApplications}</p>
        </div>
        <div className="p-6">
          <h2 className="mb-4 text-base">Applications by status</h2>
          <StatusBreakdown breakdown={data.statusBreakdown} />
        </div>
      </section>

      <div className="mt-6 grid grid-cols-[minmax(0,1fr)] gap-6 lg:grid-cols-[3fr_2fr]">
        <section className="sheet p-6">
          <div className="mb-3 flex items-baseline justify-between gap-4">
            <h2>Recent applications</h2>
            <Link className="link" to="/tracker">Open tracker</Link>
          </div>
          {data.recent.length === 0 && <p className="text-quiet">Jobs you save will show up here.</p>}
          <ul className="divide-y divide-rule">
            {data.recent.map((item) => (
              <li key={item.id} className="flex items-center gap-4 py-3">
                <span className="min-w-0 flex-1">
                  <span className="block truncate font-semibold">{item.title}</span>
                  <span className="block truncate text-sm text-quiet">{item.company}</span>
                </span>
                {item.matchScore !== null && <span className="font-bold text-pen">{formatScore(item.matchScore)}</span>}
                <span className="w-20 text-right text-sm font-semibold" style={{ color: statusColors[item.status] }}>{item.status}</span>
              </li>
            ))}
          </ul>
        </section>
        <section className="sheet p-6">
          <h2 className="mb-3">Deadlines coming up</h2>
          {data.upcomingDeadlines.length === 0 && <p className="text-quiet">No deadlines on your pending jobs.</p>}
          <ul className="divide-y divide-rule">
            {data.upcomingDeadlines.map((item) => (
              <li key={item.id} className="flex items-baseline justify-between gap-4 py-3">
                <span className="min-w-0 truncate">{item.title}</span>
                <span className="shrink-0 font-semibold text-ink">{formatDate(item.deadline)}</span>
              </li>
            ))}
          </ul>
        </section>
      </div>
    </>
  )
}
