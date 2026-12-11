import { formatScore } from '../format.js'
import { CircledScore, PenMark } from './PenMarks.jsx'

const statusText = {
  Matched: 'text-pass',
  'Partially Matched': 'text-half',
  Missing: 'text-pen',
}

function reasonFor(row) {
  if (row.method === 'Exact') return 'On your resume'
  if (row.status === 'Missing') return 'Not on your resume'
  return `Close to ${row.matchedLabel} (${Math.round(row.similarity * 100)}% similar)`
}

export default function MarkSheet({ match, title, company, children }) {
  const sections = ['Required', 'Preferred']
    .map((name) => [name, match.requirements.filter((row) => row.importance === name)])
    .filter(([, rows]) => rows.length)

  return (
    <div className="sheet">
      <div className="flex flex-wrap items-center justify-between gap-x-8 gap-y-4 border-b-2 border-ink px-5 py-5 sm:px-7">
        <div className="min-w-0">
          <p className="text-xl font-bold leading-snug text-ink">{title}</p>
          {company && <p className="text-quiet">{company}</p>}
        </div>
        <CircledScore score={formatScore(match.score)} />
      </div>

      <table className="w-full text-left">
        <caption className="sr-only">Marks for each skill the job asks for</caption>
        <thead>
          <tr className="border-b border-rule bg-tint text-sm text-quiet">
            <th scope="col" className="py-2.5 pl-5 pr-3 font-semibold sm:pl-7">Skill</th>
            <th scope="col" className="px-3 py-2.5 font-semibold">Result</th>
            <th scope="col" className="hidden px-3 py-2.5 font-semibold md:table-cell">Why</th>
            <th scope="col" className="hidden px-3 py-2.5 text-right font-semibold sm:table-cell">Max</th>
            <th scope="col" className="py-2.5 pl-3 pr-5 text-right font-semibold sm:pr-7">Marks</th>
          </tr>
        </thead>
        {sections.map(([name, rows]) => (
          <tbody key={name}>
            <tr className="border-b border-rule">
              <th scope="rowgroup" colSpan="5" className="px-5 pb-1.5 pt-4 text-sm font-semibold text-ink sm:px-7">
                {name} skills, {name === 'Required' ? '2 marks' : '1 mark'} each
              </th>
            </tr>
            {rows.map((row) => (
              <tr key={row.skill} className="border-b border-rule align-top">
                <th scope="row" className="py-3 pl-5 pr-3 font-semibold text-text sm:pl-7">
                  {row.label}
                  <span className="block text-sm font-normal text-quiet md:hidden">{reasonFor(row)}</span>
                </th>
                <td className={`px-3 py-3 font-semibold ${statusText[row.status]}`}>
                  <span className="flex items-center gap-2"><PenMark status={row.status} />{row.status}</span>
                </td>
                <td className="hidden px-3 py-3 text-quiet md:table-cell">{reasonFor(row)}</td>
                <td className="hidden px-3 py-3 text-right tabular-nums text-quiet sm:table-cell">{row.weight}</td>
                <td className="py-3 pl-3 pr-5 text-right font-semibold tabular-nums sm:pr-7">{row.points}</td>
              </tr>
            ))}
          </tbody>
        ))}
        <tfoot>
          <tr className="font-bold text-ink">
            <th scope="row" className="py-3.5 pl-5 pr-3 sm:pl-7">Total</th>
            <td className="px-3 py-3.5 font-medium text-quiet" />
            <td className="hidden md:table-cell" />
            <td className="hidden px-3 py-3.5 text-right tabular-nums sm:table-cell">{match.totalWeight}</td>
            <td className="py-3.5 pl-3 pr-5 text-right tabular-nums sm:pr-7">{match.points}</td>
          </tr>
        </tfoot>
      </table>
      <div className="border-t border-rule bg-tint px-5 py-3.5 text-quiet sm:px-7">
        {match.points} out of {match.totalWeight} marks is {formatScore(match.score)}. A partial match earns half marks.
        {children}
      </div>
    </div>
  )
}
