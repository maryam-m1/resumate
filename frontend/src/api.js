const baseUrl = `${(import.meta.env.VITE_API_URL || '').replace(/\/$/, '')}/api`
const tokenKey = 'resumateToken'

export const getToken = () => localStorage.getItem(tokenKey)
export const saveToken = (token) => localStorage.setItem(tokenKey, token)
export const clearToken = () => localStorage.removeItem(tokenKey)

async function send(path, { method = 'GET', body, isBlob } = {}) {
  const headers = {}
  const token = getToken()
  if (token) headers.Authorization = `Bearer ${token}`
  const isForm = body instanceof FormData
  if (body && !isForm) headers['Content-Type'] = 'application/json'

  let response
  try {
    response = await fetch(baseUrl + path, { method, headers, body: isForm ? body : body && JSON.stringify(body) })
  } catch {
    throw new Error('The server cannot be reached. Check that the backend is running.')
  }

  if (response.status === 401 && token && !path.startsWith('/auth/login')) {
    clearToken()
    window.dispatchEvent(new Event('resumate:loggedOut'))
  }
  if (!response.ok) {
    const data = await response.json().catch(() => null)
    const fallback = response.status >= 500
      ? 'The server had a problem. Check that the backend is running and try again.'
      : 'That did not work. Please try again.'
    throw new Error(typeof data?.detail === 'string' ? data.detail : fallback)
  }
  if (response.status === 204) return null
  return isBlob ? response : response.json()
}

export const api = {
  get: (path) => send(path),
  post: (path, body) => send(path, { method: 'POST', body }),
  put: (path, body) => send(path, { method: 'PUT', body }),
  patch: (path, body) => send(path, { method: 'PATCH', body }),
  remove: (path) => send(path, { method: 'DELETE' }),
}

export async function downloadFile(path, fallbackName) {
  const response = await send(path, { isBlob: true })
  const header = response.headers.get('Content-Disposition') || ''
  const name = header.match(/filename="(.+?)"/)?.[1] || fallbackName
  const url = URL.createObjectURL(await response.blob())
  const anchor = document.createElement('a')
  anchor.href = url
  anchor.download = name
  anchor.click()
  setTimeout(() => URL.revokeObjectURL(url), 1000)
}
