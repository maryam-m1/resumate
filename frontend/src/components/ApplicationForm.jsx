import { useState } from 'react'
import { api } from '../api.js'
import { statuses } from '../format.js'
import { useToast } from '../toast.jsx'
import { ErrorNote, Field, Modal, SelectField, TextField } from './ui.jsx'

const blank = { title: '', company: '', link: '', deadline: '', appliedDate: '', notes: '', status: 'Pending' }

export default function ApplicationForm({ initial, applicationId, onClose, onSaved }) {
  const [values, setValues] = useState(() => {
    const filled = { ...blank }
    Object.keys(blank).forEach((key) => {
      if (initial?.[key]) filled[key] = initial[key]
    })
    return filled
  })
  const [error, setError] = useState('')
  const [isBusy, setIsBusy] = useState(false)
  const showToast = useToast()
  const set = (key) => (value) => setValues((current) => ({ ...current, [key]: value }))

  const submit = async (event) => {
    event.preventDefault()
    setIsBusy(true)
    setError('')
    const body = { ...values, deadline: values.deadline || null, appliedDate: values.appliedDate || null }
    try {
      const saved = applicationId
        ? await api.patch(`/applications/${applicationId}`, body)
        : await api.post('/applications', { ...body, reportId: initial?.reportId || null })
      showToast(applicationId ? 'Changes saved' : 'Saved to tracker')
      onSaved(saved)
    } catch (failure) {
      setError(failure.message)
      setIsBusy(false)
    }
  }

  return (
    <Modal title={applicationId ? 'Edit application' : 'Save to tracker'} onClose={onClose}>
      <form onSubmit={submit} className="grid gap-4 sm:grid-cols-2">
        <TextField label="Job title" value={values.title} onChange={set('title')} required maxLength={160} />
        <TextField label="Company" value={values.company} onChange={set('company')} maxLength={160} />
        <TextField label="Link to the job post" type="url" placeholder="https://" value={values.link} onChange={set('link')} className="sm:col-span-2" />
        <SelectField label="Status" value={values.status} onChange={set('status')} options={statuses.map((name) => [name, name])} className="sm:col-span-2" />
        <TextField label="Deadline" type="date" value={values.deadline} onChange={set('deadline')} />
        <TextField label="Date applied" type="date" value={values.appliedDate} onChange={set('appliedDate')} />
        <Field label="Notes" className="sm:col-span-2">
          {({ id }) => (
            <textarea id={id} className="field" rows="3" maxLength={4000} value={values.notes} onChange={(event) => set('notes')(event.target.value)} />
          )}
        </Field>
        <div className="sm:col-span-2"><ErrorNote>{error}</ErrorNote></div>
        <div className="flex flex-wrap justify-end gap-3 sm:col-span-2">
          <button type="button" className="btn" onClick={onClose}>Cancel</button>
          <button type="submit" className="btn btn-main" disabled={isBusy}>{applicationId ? 'Save changes' : 'Save to tracker'}</button>
        </div>
      </form>
    </Modal>
  )
}
