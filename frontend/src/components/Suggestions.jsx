import { useToast } from '../toast.jsx'

function Section({ title, children }) {
  return (
    <section className="border-b border-rule p-6 last:border-0 sm:p-7">
      <h2 className="mb-4">{title}</h2>
      {children}
    </section>
  )
}

export function GapPanel({ gaps, learnFirst, highlights }) {
  return (
    <>
      <Section title="Skills to work on">
        {gaps.length === 0 && <p className="text-quiet">Nothing is missing. Your resume covers every skill in this post.</p>}
        <ol className="divide-y divide-rule">
          {gaps.map((gap) => (
            <li key={gap.skill} className="grid grid-cols-[2rem_1fr_auto] items-baseline gap-x-3 py-3">
              <span className="font-bold tabular-nums text-quiet">{gap.rank}</span>
              <span>
                <span className="font-semibold">{gap.label}</span>
                <span className="block text-sm text-quiet">
                  {gap.importance}{gap.closest && `, close to ${gap.closest} on your resume`}
                </span>
              </span>
              <span className={`text-right font-semibold ${gap.status === 'Missing' ? 'text-pen' : 'text-half'}`}>
                {gap.status}
                <span className="block text-sm font-normal text-quiet">{gap.pointsLost} {gap.pointsLost === 1 ? 'mark' : 'marks'} lost</span>
              </span>
            </li>
          ))}
        </ol>
      </Section>
      {learnFirst.length > 0 && (
        <Section title="What to learn first">
          <ol className="grid gap-5">
            {learnFirst.map((item, index) => (
              <li key={item.skill} className="grid grid-cols-[2rem_1fr] gap-x-3">
                <span className="font-bold tabular-nums text-quiet">{index + 1}</span>
                <div className="max-w-2xl">
                  <h3>{item.skill}</h3>
                  <p>{item.reason}</p>
                  <p className="mt-1.5 border-l-4 border-pass bg-pass-tint px-3 py-2"><strong>First step:</strong> {item.firstStep}</p>
                </div>
              </li>
            ))}
          </ol>
        </Section>
      )}
      {highlights.length > 0 && (
        <Section title="What to highlight">
          <ul className="grid gap-4">
            {highlights.map((item) => (
              <li key={item.item} className="max-w-2xl">
                <h3>{item.item}</h3>
                <p>{item.reason}</p>
              </li>
            ))}
          </ul>
        </Section>
      )}
    </>
  )
}

export function RewritePanel({ rewrites, removed }) {
  const showToast = useToast()

  const copy = async (text) => {
    try {
      await navigator.clipboard.writeText(text)
      showToast('Copied')
    } catch {
      showToast('Copying is blocked here. Select the text and copy it yourself.', 'error')
    }
  }

  return (
    <>
      <Section title="Better bullet points for this job">
        {rewrites.length === 0 && <p className="text-quiet">No honest rewrites were found. Your bullets may already fit, or your resume needs more detail.</p>}
        <ul className="grid gap-7">
          {rewrites.map((item) => (
            <li key={item.original + item.rewritten} className="max-w-3xl">
              <p className="text-quiet line-through decoration-pen decoration-2"><span className="sr-only">Now: </span>{item.original}</p>
              <p className="mt-1.5 text-lg font-semibold"><span className="sr-only">Better: </span>{item.rewritten}</p>
              <p className="mt-1 text-quiet">{item.reason}</p>
              <button type="button" className="btn btn-small mt-2.5" onClick={() => copy(item.rewritten)}>Copy</button>
            </li>
          ))}
        </ul>
      </Section>
      {removed.length > 0 && (
        <Section title="Removed by the fact check">
          <p className="mb-3 max-w-2xl text-quiet">The AI wrote these, but they claim things your resume does not say, so they were taken out.</p>
          <ul className="grid list-disc gap-2 pl-5">
            {removed.map((text, index) => <li key={index}>{text}</li>)}
          </ul>
        </Section>
      )}
    </>
  )
}
