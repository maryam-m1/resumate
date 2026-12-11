import { useState } from 'react'
import { Field, TextField } from './ui.jsx'

const sections = [
  {
    key: 'education', title: 'Education', add: 'Add education',
    fields: [['degree', 'Degree'], ['institution', 'Institution'], ['startDate', 'Start'], ['endDate', 'End'], ['grade', 'Grade']],
  },
  {
    key: 'experience', title: 'Experience', add: 'Add experience', bullets: true,
    fields: [['title', 'Job title'], ['company', 'Company'], ['startDate', 'Start'], ['endDate', 'End']],
  },
  {
    key: 'projects', title: 'Projects', add: 'Add project', bullets: true, technologies: true,
    fields: [['name', 'Project name']],
  },
  {
    key: 'certifications', title: 'Certifications', add: 'Add certification',
    fields: [['name', 'Certification'], ['issuer', 'Issued by'], ['year', 'Year']],
  },
]

function AreaField({ label, hint, value, onChange, rows = 3, className }) {
  return (
    <Field label={label} hint={hint} className={className}>
      {({ id }) => <textarea id={id} className="field" rows={rows} value={value} onChange={(event) => onChange(event.target.value)} />}
    </Field>
  )
}

function TagField({ label, hint, values, onChange, className }) {
  const [draft, setDraft] = useState('')

  const add = () => {
    const names = draft.split(',').map((name) => name.trim()).filter(Boolean)
    const known = values.map((value) => value.toLowerCase())
    const fresh = names.filter((name, index) => !known.includes(name.toLowerCase()) && names.indexOf(name) === index)
    if (fresh.length) onChange([...values, ...fresh])
    setDraft('')
  }

  return (
    <Field label={label} hint={hint} className={className}>
      {({ id }) => (
        <>
          <ul className="mb-2 flex flex-wrap gap-2 empty:hidden">
            {values.map((value) => (
              <li key={value} className="flex items-center rounded-[4px] border border-rule bg-tint pl-2.5 font-medium">
                {value}
                <button
                  type="button"
                  className="px-2.5 py-1 text-lg leading-none text-quiet hover:text-pen"
                  aria-label={`Remove ${value}`}
                  onClick={() => onChange(values.filter((item) => item !== value))}
                >
                  ×
                </button>
              </li>
            ))}
          </ul>
          <input
            id={id}
            className="field"
            placeholder="Type and press Enter"
            value={draft}
            onChange={(event) => setDraft(event.target.value)}
            onBlur={add}
            onKeyDown={(event) => {
              if (event.key !== 'Enter') return
              event.preventDefault()
              add()
            }}
          />
        </>
      )}
    </Field>
  )
}

function emptyItem(section) {
  const item = Object.fromEntries(section.fields.map(([name]) => [name, '']))
  if (section.bullets) item.bullets = []
  if (section.technologies) item.technologies = []
  return item
}

export default function ProfileEditor({ parsed, onSave, isBusy }) {
  const [profile, setProfile] = useState(parsed)
  const [isDirty, setIsDirty] = useState(false)

  const change = (key, value) => {
    setProfile((current) => ({ ...current, [key]: value }))
    setIsDirty(true)
  }
  const setPersonal = (key) => (value) => change('personal', { ...profile.personal, [key]: value })
  const setItem = (key, index, name, value) =>
    change(key, profile[key].map((item, position) => (position === index ? { ...item, [name]: value } : item)))

  const submit = async (event) => {
    event.preventDefault()
    const tidy = (list) => list.map((line) => line.trim()).filter(Boolean)
    const clean = {
      ...profile,
      experience: profile.experience.map((item) => ({ ...item, bullets: tidy(item.bullets) })),
      projects: profile.projects.map((item) => ({ ...item, bullets: tidy(item.bullets) })),
    }
    if (await onSave(clean)) {
      setProfile(clean)
      setIsDirty(false)
    }
  }

  return (
    <form onSubmit={submit} className="sheet">
      <div className="grid gap-5 border-b border-rule p-6 sm:p-7">
        <AreaField label="AI summary" value={profile.summary} onChange={(value) => change('summary', value)} />
        <TagField label="Skills" hint="These are what your score is based on, so fix anything wrong here." values={profile.skills} onChange={(value) => change('skills', value)} />
      </div>

      <section className="grid gap-4 border-b border-rule p-6 sm:grid-cols-2 sm:p-7">
        <h2 className="sm:col-span-2">Personal details</h2>
        <TextField label="Name" value={profile.personal.name} onChange={setPersonal('name')} />
        <TextField label="Email" value={profile.personal.email} onChange={setPersonal('email')} />
        <TextField label="Phone" value={profile.personal.phone} onChange={setPersonal('phone')} />
        <TextField label="Location" value={profile.personal.location} onChange={setPersonal('location')} />
        <TagField label="Links" values={profile.personal.links} onChange={setPersonal('links')} className="sm:col-span-2" />
      </section>

      {sections.map((section) => (
        <section key={section.key} className="border-b border-rule p-6 sm:p-7">
          <h2>{section.title}</h2>
          {profile[section.key].map((item, index) => (
            <div key={index} className="mt-5 grid gap-4 border-l-4 border-desk pl-4 sm:grid-cols-2 sm:pl-5">
              {section.fields.map(([name, label]) => (
                <TextField key={name} label={label} value={item[name]} onChange={(value) => setItem(section.key, index, name, value)} />
              ))}
              {section.technologies && (
                <TagField label="Technologies" values={item.technologies} onChange={(value) => setItem(section.key, index, 'technologies', value)} className="sm:col-span-2" />
              )}
              {section.bullets && (
                <AreaField
                  label="Bullet points"
                  hint="One per line"
                  rows={Math.max(3, item.bullets.length + 1)}
                  value={item.bullets.join('\n')}
                  onChange={(value) => setItem(section.key, index, 'bullets', value.split('\n'))}
                  className="sm:col-span-2"
                />
              )}
              <div className="sm:col-span-2">
                <button type="button" className="btn btn-small btn-danger" onClick={() => change(section.key, profile[section.key].filter((_, position) => position !== index))}>
                  Remove
                </button>
              </div>
            </div>
          ))}
          <button type="button" className="btn btn-small mt-5" onClick={() => change(section.key, [...profile[section.key], emptyItem(section)])}>{section.add}</button>
        </section>
      ))}

      <div className="sticky bottom-0 flex flex-wrap items-center justify-end gap-4 bg-white p-4 sm:px-7">
        <span className="text-quiet">{isDirty ? 'You have unsaved changes' : 'All changes saved'}</span>
        <button type="submit" className="btn btn-main" disabled={!isDirty || isBusy}>Save corrections</button>
      </div>
    </form>
  )
}
