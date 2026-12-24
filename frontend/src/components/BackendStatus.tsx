import { useEffect, useState } from 'react'
import { ApiError, API_URL, apiFetch } from '../lib/api'
type Health = { status: string }
// 'checking' -> waiting for the first answer
// 'slow'     -> still waiting after 5 s (free host waking up)
// 'ok'       
// 'error'    -> backend answered 200-> no answer or an error status
type Status = 'checking' | 'slow' | 'ok' | 'error'

export default function BackendStatus() {
  const [status, setStatus] = useState<Status>('checking')
  const [message, setMessage] = useState('')
  const [attempt, setAttempt] = useState(0) // bump to retry
  useEffect(() => {
    const controller = new AbortController()
    const slowTimer = setTimeout(() => setStatus('slow'), 5000)
    apiFetch<Health>('/api/health', { signal: controller.signal })
      .then(() => setStatus('ok'))
      .catch((err: unknown) => {
        if (controller.signal.aborted) return // component went away; ignore
        setStatus('error')
        setMessage(err instanceof ApiError ? err.message : 'Unexpected error.')
      })
      .finally(() => clearTimeout(slowTimer))
    // Cleanup runs when the component unmounts or before the effect re-runs.
    return () => {
      controller.abort()
      clearTimeout(slowTimer)
    }
  }, [attempt])
  if (status === 'ok') {
    return (
      <p role="status" className="rounded-md bg-emerald-50 px-3 py-2 text-sm text-emerald-800">
        ● Backend connected
      </p>
    )
  }
  if (status === 'error') {
    return (
      <div role="alert" className="rounded-md bg-red-50 px-3 py-2 text-sm text-red-800">
        <p>
          ● Backend not reachable at <code>{API_URL}</code>. {message}
        </p>
        <button
          type="button"
          onClick={() => {
            setStatus('checking')
            setAttempt((n) => n + 1)
          }}
          className="mt-1 font-medium underline"
        >
          Try again
        </button>
      </div>
    )
  }
  return (
    <p role="status" className="rounded-md bg-amber-50 px-3 py-2 text-sm text-amber-800">
      {status === 'slow'
        ? '● Waking up the server - this can take up to a minute on free hosting…'
        : '● Checking backend…'}
    </p>
  )
}