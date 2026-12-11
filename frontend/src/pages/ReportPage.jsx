import { useState } from 'react'
import { Link, useNavigate, useParams } from 'react-router-dom'
import { api } from '../api.js'
import ApplicationForm from '../components/ApplicationForm.jsx'
import CoverLetter from '../components/CoverLetter.jsx'
import MarkSheet from '../components/MarkSheet.jsx'
import { GapPanel, RewritePanel } from '../components/Suggestions.jsx'
import { ErrorNote, Loading, TabPanel, Tabs } from '../components/ui.jsx'
import { formatDate } from '../format.js'
import { useToast } from '../toast.jsx'
import { useLoad } from '../useLoad.js'

const tabs = [['marks', 'Score'], ['gaps', 'Skill gaps'], ['resume', 'Resume fixes'], ['letter', 'Cover letter'], ['job', 'Job details'], ['run', 'How it was made']]

function JobDetails({ job }) {
  const facts = [['Experience level', job.experienceLevel], ['Education', job.educationRequirement]].filter(([, value]) => value)
  return (
    <div className="p-6 sm:p-7">
      <dl className="grid gap-4 sm:grid-cols-2">
        {facts.map(([label, value]) => (
          <div key={label}>
            <dt className="label">{label}</dt>
            <dd>{value}</dd>
          </div>
        ))}
      </dl>
      {job.responsibilities.length > 0 && (
        <>
          <h2 className="mb-3 mt-6">Key responsibilities</h2>
          <ul className="grid max-w-2xl list-disc gap-1.5 pl-5">{job.responsibilities.map((text) => <li key={text}>{text}</li>)}</ul>
        </>
      )}
      {!facts.length && !job.responsibilities.length && <p className="text-quiet">The job post does not mention any extra details.</p>}
    </div>
  )
}

function RunDetails({ metrics, match }) {
  return (
    <div className="p-6 sm:p-7">
      <p className="mb-5 max-w-2xl text-quiet">The LangGraph steps that produced this report. Each one reads and adds to the same shared state.</p>
      <ol className="max-w-2xl divide-y divide-rule border-y border-rule">
        {metrics.nodes.map((node, index) => (
          <li key={node.node} className="grid grid-cols-[2rem_1fr_auto] gap-x-3 py-3">
            <span className="font-bold tabular-nums text-quiet">{index + 1}</span>
            <span>
              <span className="font-semibold">{node.node}</span>
              {node.note && <span className="block text-sm text-quiet">{node.note}</span>}
            </span>
            <span className="text-quiet">{node.seconds.toFixed(2)} s</span>
          </li>
        ))}
      </ol>
      <p className="mt-5 text-quiet">
        {metrics.seconds.toFixed(1)} seconds in total, {metrics.totalTokens.toLocaleString()} tokens, about ${metrics.costUsd.toFixed(4)}.
        Similarity of {match.thresholds.upper} or more is a match, and {match.thresholds.lower} or more is a partial match.
      </p>
    </div>
  )
}

export default function ReportPage() {
  const { reportId } = useParams()
  return <Report key={reportId} reportId={reportId} />
}

function Report({ reportId }) {
  const navigate = useNavigate()
  const { data: report, setData: setReport, error, reload } = useLoad(`/matches/${reportId}`)
  const [tab, setTab] = useState('marks')
  const [letterDraft, setLetterDraft] = useState(null)
  const [isSaving, setIsSaving] = useState(false)
  const [isBusy, setIsBusy] = useState(false)
  const showToast = useToast()

  if (error) return <ErrorNote onRetry={reload}>{error}</ErrorNote>
  if (!report) return <Loading text="Loading your report" />

  const matchAgain = async () => {
    setIsBusy(true)
    try {
      const fresh = await api.post('/matches', { jobId: report.jobId })
      showToast('Matched again with your current resume')
      navigate(`/reports/${fresh.id}`)
    } catch (failure) {
      showToast(failure.message, 'error')
      setIsBusy(false)
    }
  }

  return (
    <>
      <div className="mb-6 flex flex-wrap items-end justify-between gap-4">
        <div className="min-w-0">
          <h1>{report.job.title}</h1>
          <p className="mt-1 text-quiet">
            {[report.job.company, `marked against ${report.resumeLabel}`, formatDate(report.createdAt)].filter(Boolean).join(', ')}
          </p>
        </div>
        <div className="flex flex-wrap gap-3">
          <button type="button" className="btn" disabled={isBusy} onClick={matchAgain}>{isBusy ? 'Matching…' : 'Match again'}</button>
          {report.job.link && <a className="btn" href={report.job.link} target="_blank" rel="noreferrer">Open job post</a>}
          {report.applicationId
            ? <Link className="btn btn-main" to="/tracker">View in tracker</Link>
            : <button type="button" className="btn btn-main" onClick={() => setIsSaving(true)}>Save to tracker</button>}
        </div>
      </div>

      <Tabs label="Report sections" tabs={tabs} active={tab} onChange={setTab} />
      <TabPanel id={tab} className={tab === 'marks' ? '' : 'sheet'}>
        {tab === 'marks' && (
          <MarkSheet match={report.match} title={report.job.title} company={report.job.company}>
            <p className="mt-1.5">
              Overall text similarity is {report.match.overallSimilarity}%. It compares the full resume with the full job post and is not part of the score.
            </p>
          </MarkSheet>
        )}
        {tab === 'gaps' && <GapPanel gaps={report.gaps} learnFirst={report.suggestions?.learnFirst || []} highlights={report.suggestions?.highlights || []} />}
        {tab === 'resume' && <RewritePanel rewrites={report.suggestions?.rewrites || []} removed={report.suggestions?.removed || []} />}
        {tab === 'letter' && (
          <CoverLetter
            reportId={reportId}
            letter={report.coverLetter}
            draft={letterDraft}
            onDraft={setLetterDraft}
            onChange={(coverLetter) => setReport((current) => ({ ...current, coverLetter }))}
          />
        )}
        {tab === 'job' && <JobDetails job={report.job} />}
        {tab === 'run' && <RunDetails metrics={report.metrics} match={report.match} />}
      </TabPanel>

      {isSaving && (
        <ApplicationForm
          initial={{ title: report.job.title, company: report.job.company, link: report.job.link, reportId }}
          onClose={() => setIsSaving(false)}
          onSaved={(saved) => {
            setReport((current) => ({ ...current, applicationId: saved.id }))
            setIsSaving(false)
          }}
        />
      )}
    </>
  )
}
