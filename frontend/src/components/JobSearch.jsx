import { useState } from 'react'
import { api } from '../api.js'
import { formatDate } from '../format.js'
import { useLoad } from '../useLoad.js'
import { ErrorNote, Loading, SelectField, TextField } from './ui.jsx'

const jobTypes = [
  ['', 'Any type'], ['internship', 'Internship'], ['full_time', 'Full time'],
  ['part_time', 'Part time'], ['contract', 'Contract'], ['permanent', 'Permanent'],
]

export default function JobSearch({ onPick }) {
  const { data: options, error: optionsError, reload } = useLoad('/jobs/search/options')
  const [query, setQuery] = useState({ keyword: '', location: '', country: 'gb', jobType: '' })
  const [results, setResults] = useState(null)
  const [page, setPage] = useState(1)
  const [error, setError] = useState('')
  const [isBusy, setIsBusy] = useState(false)
  const set = (key) => (value) => setQuery((current) => ({ ...current, [key]: value }))

  const search = async (nextPage) => {
    setIsBusy(true)
    setError('')
    try {
      setResults(await api.get(`/jobs/search?${new URLSearchParams({ ...query, page: nextPage })}`))
      setPage(nextPage)
    } catch (failure) {
      setError(failure.message)
    }
    setIsBusy(false)
  }

  if (optionsError) return <ErrorNote onRetry={reload}>{optionsError}</ErrorNote>
  if (!options) return <Loading text="Loading job search" />
  if (!options.configured) {
    return (
      <p className="max-w-xl text-quiet">
        Job search is off because the Adzuna keys are not set. Add them to backend/.env to turn it on, or paste a job post instead.
      </p>
    )
  }

  return (
    <>
      <form
        className="grid items-end gap-4 sm:grid-cols-2 lg:grid-cols-[2fr_1.5fr_1.2fr_1fr_auto]"
        onSubmit={(event) => {
          event.preventDefault()
          search(1)
        }}
      >
        <TextField label="Keyword" placeholder="python developer" value={query.keyword} onChange={set('keyword')} required minLength={2} />
        <TextField label="City or area" value={query.location} onChange={set('location')} />
        <SelectField label="Country" value={query.country} onChange={set('country')} options={Object.entries(options.countries)} />
        <SelectField label="Job type" value={query.jobType} onChange={set('jobType')} options={jobTypes} />
        <button type="submit" className="btn btn-main" disabled={isBusy}>Search</button>
      </form>
      <p className="mt-3 text-sm text-quiet">Adzuna does not list jobs in Pakistan. For local jobs, paste the job post.</p>
      <div className="mt-4"><ErrorNote>{error}</ErrorNote></div>
      {results && (
        <>
          <p className="mt-4 font-semibold" role="status">{results.total.toLocaleString()} jobs found</p>
          <ul className="divide-y divide-rule">
            {results.jobs.map((job) => (
              <li key={job.id} className="flex flex-wrap items-start justify-between gap-4 py-4">
                <div className="min-w-0 max-w-2xl flex-1 basis-72">
                  <h3>{job.title}</h3>
                  <p className="text-sm text-quiet">{[job.company, job.location, job.jobType, formatDate(job.posted)].filter(Boolean).join(', ')}</p>
                  <p className="mt-1 line-clamp-2">{job.description}</p>
                  <a className="link text-sm" href={job.link} target="_blank" rel="noreferrer">Open full post</a>
                </div>
                <button type="button" className="btn btn-small" onClick={() => onPick(job)}>Use this job</button>
              </li>
            ))}
          </ul>
          <div className="flex gap-3">
            {page > 1 && <button type="button" className="btn btn-small" disabled={isBusy} onClick={() => search(page - 1)}>Previous</button>}
            {page < 20 && page * 10 < results.total && <button type="button" className="btn btn-small" disabled={isBusy} onClick={() => search(page + 1)}>Next</button>}
          </div>
        </>
      )}
    </>
  )
}
