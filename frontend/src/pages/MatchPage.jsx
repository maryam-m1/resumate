import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { api } from '../api.js'
import JobSearch from '../components/JobSearch.jsx'
import { ErrorNote, Field, Loading, SelectField, TabPanel, Tabs, TextField } from '../components/ui.jsx'
import { useLoad } from '../useLoad.js'

const minimumLength = 80

export default function MatchPage() {
  const navigate = useNavigate()
  const { data: resumes, error: loadError, reload } = useLoad('/resumes')
  const [tab, setTab] = useState('paste')
  const [job, setJob] = useState({ title: '', company: '', link: '', description: '' })
  const [resumeId, setResumeId] = useState('')
  const [wantsLetter, setWantsLetter] = useState(false)
  const [isFromSearch, setIsFromSearch] = useState(false)
  const [error, setError] = useState('')
  const [isBusy, setIsBusy] = useState(false)
  const set = (key) => (value) => setJob((current) => ({ ...current, [key]: value }))

  if (loadError) return <ErrorNote onRetry={reload}>{loadError}</ErrorNote>
  if (!resumes) return <Loading />

  if (!resumes.length) {
    return (
      <>
        <h1 className="mb-6">Match a job</h1>
        <div className="sheet p-7">
          <h2>Upload your resume first</h2>
          <p className="mb-5 mt-1 text-quiet">Your resume is what each job gets compared with.</p>
          <Link className="btn btn-main" to="/resume">Upload resume</Link>
        </div>
      </>
    )
  }

  const submit = async (event) => {
    event.preventDefault()
    if (job.description.trim().length < minimumLength) {
      setError('That job post is too short to mark. Paste the full text, including the requirements.')
      return
    }
    setIsBusy(true)
    setError('')
    try {
      const report = await api.post('/matches', { job, resumeId: resumeId || null, coverLetter: wantsLetter })
      navigate(`/reports/${report.id}`)
    } catch (failure) {
      setError(failure.message)
      setIsBusy(false)
    }
  }

  return (
    <>
      <h1 className="mb-6">Match a job</h1>
      <Tabs label="How to add the job" active={tab} onChange={setTab} tabs={[['paste', 'Paste a job post'], ['search', 'Search jobs']]} />
      <TabPanel id={tab} className="sheet p-6 sm:p-7">
        {tab === 'search' ? (
          <JobSearch
            onPick={(picked) => {
              setJob({ title: picked.title, company: picked.company, link: picked.link, description: picked.description })
              setIsFromSearch(true)
              setTab('paste')
            }}
          />
        ) : (
          <form onSubmit={submit} className="grid gap-5">
            {isFromSearch && (
              <p className="rounded-md border border-half bg-half-tint px-4 py-3 text-half">
                Adzuna only shares the start of each job post. <a className="link" href={job.link} target="_blank" rel="noreferrer">Open the full post</a> and paste all of it here for a fair score.
              </p>
            )}
            <Field label="Job description">
              {({ id }) => (
                <textarea
                  id={id}
                  className="field"
                  rows="12"
                  maxLength={20000}
                  required
                  placeholder="Paste the whole job post, including the requirements"
                  value={job.description}
                  onChange={(event) => set('description')(event.target.value)}
                />
              )}
            </Field>
            <details open={isFromSearch}>
              <summary className="font-semibold text-ink">Add title, company and link (optional)</summary>
              <div className="mt-4 grid gap-4 sm:grid-cols-2">
                <TextField label="Job title" value={job.title} onChange={set('title')} maxLength={160} />
                <TextField label="Company" value={job.company} onChange={set('company')} maxLength={160} />
                <TextField label="Link to the job post" type="url" placeholder="https://" value={job.link} onChange={set('link')} className="sm:col-span-2" />
              </div>
            </details>
            {resumes.length > 1 && (
              <SelectField
                label="Resume to use"
                className="sm:max-w-sm"
                value={resumeId || resumes.find((item) => item.isActive)?.id}
                onChange={setResumeId}
                options={resumes.map((item) => [item.id, item.label])}
              />
            )}
            <label className="flex items-center gap-3">
              <input type="checkbox" className="size-5 accent-ink" checked={wantsLetter} onChange={(event) => setWantsLetter(event.target.checked)} />
              Write a cover letter too
            </label>
            <ErrorNote>{error}</ErrorNote>
            <div className="flex flex-wrap items-center gap-4">
              <button type="submit" className="btn btn-main" disabled={isBusy}>{isBusy ? 'Marking your resume…' : 'Mark my resume'}</button>
              {isBusy && <p className="text-quiet" role="status">Reading the job post and comparing skills. This can take up to 30 seconds.</p>}
            </div>
          </form>
        )}
      </TabPanel>
    </>
  )
}
