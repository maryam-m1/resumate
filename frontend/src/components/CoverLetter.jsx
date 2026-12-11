import { useState } from 'react'
import { api, downloadFile } from '../api.js'
import { useToast } from '../toast.jsx'
import { ConfirmModal, ErrorNote, SelectField } from './ui.jsx'

const tones = [['formal', 'Formal'], ['friendly', 'Friendly']]
const lengths = [['short', 'Short'], ['medium', 'Medium'], ['long', 'Long']]

export default function CoverLetter({ reportId, letter, onChange, draft, onDraft }) {
  const [tone, setTone] = useState(letter?.tone || 'formal')
  const [length, setLength] = useState(letter?.length || 'medium')
  const [isBusy, setIsBusy] = useState(false)
  const [isConfirming, setIsConfirming] = useState(false)
  const [error, setError] = useState('')
  const showToast = useToast()
  const content = draft ?? letter?.content ?? ''
  const isDirty = letter && content !== letter.content

  const run = async (action) => {
    setIsBusy(true)
    setError('')
    try {
      await action()
    } catch (failure) {
      setError(failure.message)
    }
    setIsBusy(false)
  }

  const generate = () => run(async () => {
    const fresh = await api.post(`/matches/${reportId}/cover-letter`, { tone, length })
    onDraft(null)
    onChange(fresh)
    showToast('Cover letter ready')
  })

  const save = async () => {
    const saved = await api.put(`/cover-letters/${letter.id}`, { content })
    onDraft(null)
    onChange(saved)
  }

  const exportAs = (format) => run(async () => {
    if (isDirty) await save()
    await downloadFile(`/cover-letters/${letter.id}/export?format=${format}`, `cover-letter.${format}`)
  })

  const copy = async () => {
    try {
      await navigator.clipboard.writeText(content)
      showToast('Copied')
    } catch {
      showToast('Copying is blocked here. Select the text and copy it yourself.', 'error')
    }
  }

  return (
    <div className="p-6 sm:p-7">
      <div className="flex flex-wrap items-end gap-4">
        <SelectField label="Tone" value={tone} onChange={setTone} options={tones} className="w-36" />
        <SelectField label="Length" value={length} onChange={setLength} options={lengths} className="w-36" />
        <button type="button" className={`btn ${letter ? '' : 'btn-main'}`} disabled={isBusy} onClick={() => (letter ? setIsConfirming(true) : generate())}>
          {isBusy ? 'Working…' : letter ? 'Write again' : 'Write cover letter'}
        </button>
      </div>
      {!letter && <p className="mt-4 max-w-xl text-quiet">The letter only uses what is on your resume and in the job post. You can edit it before you use it.</p>}
      {error && <div className="mt-4"><ErrorNote>{error}</ErrorNote></div>}
      {letter && (
        <>
          {letter.warnings?.length > 0 && (
            <div className="mt-5 rounded-md border border-half bg-half-tint px-4 py-3 text-half">
              <p className="font-semibold">Check these before you send it</p>
              <ul className="list-disc pl-5">{letter.warnings.map((text) => <li key={text}>{text}</li>)}</ul>
            </div>
          )}
          <textarea
            className="field mt-5 max-w-3xl font-letter text-lg leading-relaxed sm:p-8"
            aria-label="Cover letter"
            rows="20"
            maxLength={8000}
            value={content}
            onChange={(event) => onDraft(event.target.value)}
          />
          <div className="mt-4 flex flex-wrap gap-3">
            <button
              type="button"
              className="btn btn-main"
              disabled={!isDirty || isBusy || !content.trim()}
              onClick={() => run(async () => {
                await save()
                showToast('Letter saved')
              })}
            >
              Save letter
            </button>
            <button type="button" className="btn" onClick={copy}>Copy</button>
            <button type="button" className="btn" disabled={isBusy || !content.trim()} onClick={() => exportAs('pdf')}>Download PDF</button>
            <button type="button" className="btn" disabled={isBusy || !content.trim()} onClick={() => exportAs('docx')}>Download Word</button>
          </div>
        </>
      )}
      {isConfirming && (
        <ConfirmModal
          title="Write the letter again?"
          text="The new letter replaces this one, including any edits you made."
          action="Write again"
          onClose={() => setIsConfirming(false)}
          onConfirm={() => {
            setIsConfirming(false)
            generate()
          }}
        />
      )}
    </div>
  )
}
