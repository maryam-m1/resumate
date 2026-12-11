export const statuses = ['Pending', 'Applied', 'Interview', 'Rejected', 'Selected']

export const statusColors = {
  Pending: '#6b76a0',
  Applied: '#2f4bd0',
  Interview: '#b57200',
  Rejected: '#c0161d',
  Selected: '#1b6b40',
}

export function formatDate(value) {
  if (!value) return ''
  const date = new Date(value.length === 10 ? `${value}T00:00:00` : value)
  return date.toLocaleDateString('en-GB', { day: 'numeric', month: 'short', year: 'numeric' })
}

export const formatScore = (score) => `${Number(score.toFixed(1))}%`
