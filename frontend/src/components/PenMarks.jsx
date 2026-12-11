const statusPaths = {
  Matched: { color: '#1b6b40', path: 'M4 13.500c2.200 1.500 3.800 3.500 5 6C11 13.500 14.500 8 20.500 3.500' },
  'Partially Matched': { color: '#8a5700', path: 'M4 13.500c2.200 1.500 3.800 3.500 5 6C11 13.500 14.500 8 20.500 3.500M13.500 17.500l6.500-5' },
  Missing: { color: '#c0161d', path: 'M5 5.500c5 3.500 9.500 8 14 13.500M19 4.500C13.500 9 9.500 13.500 5.500 19.500' },
}

export function PenMark({ status }) {
  const { color, path } = statusPaths[status]
  return (
    <svg viewBox="0 0 24 24" className="size-6 shrink-0" fill="none" stroke={color} strokeWidth="2.600" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
      <path d={path} />
    </svg>
  )
}

export function CircledScore({ score, size = 'large' }) {
  const textSize = size === 'large' ? 'text-4xl sm:text-5xl px-8 py-5' : 'text-2xl px-6 py-3'
  return (
    <span className={`relative inline-block font-extrabold tracking-tight text-pen ${textSize}`}>
      <svg viewBox="0 0 200 100" preserveAspectRatio="none" className="absolute inset-0 size-full overflow-visible" fill="none" aria-hidden="true">
        <path
          className="penStroke penDraw"
          pathLength="1"
          d="M122 7C72 1 12 14 7 49c-5 33 50 46 101 43 50-3 89-19 87-47C193 16 140 4 84 9"
          stroke="#c0161d"
          strokeWidth="3"
          strokeLinecap="round"
          vectorEffect="non-scaling-stroke"
        />
      </svg>
      {score}
    </span>
  )
}
