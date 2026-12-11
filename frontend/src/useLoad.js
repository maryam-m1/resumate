import { useCallback, useEffect, useState } from 'react'
import { api } from './api.js'

export function useLoad(path) {
  const [data, setData] = useState(null)
  const [error, setError] = useState('')

  const reload = useCallback(() => {
    setError('')
    return api.get(path).then(setData).catch((failure) => setError(failure.message))
  }, [path])

  useEffect(() => {
    reload()
  }, [reload])

  return { data, setData, error, reload }
}
