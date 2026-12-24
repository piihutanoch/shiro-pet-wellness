
// One place for every call to the Shiro backend.
// Pages never call fetch() directly; they call apiFetch(), so base URL,
// timeouts and error handling are written once.

export const API_URL = (import.meta.env.VITE_API_URL ?? 'http://localhost:8000').replace(/\/$/, '')

// Free hosting can take ~1 minute to wake up, so wait long enough.
const DEFAULT_TIMEOUT_MS = 70_000

// An error we can show to the user: status is 0 when no HTTP response arrived
// (backend down, network error, CORS blocked, timeout).
export class ApiError extends Error {
  status: number
  code: string

  constructor(status: number, code: string, message: string) {
    super(message)
    this.name = 'ApiError'
    this.status = status
    this.code = code
  }
}

// The backend's error shape: { "error": { "code", "message" } }
type ErrorBody = { error?: { code?: string; message?: string } }

export async function apiFetch<T>(
  path: string,
  options: RequestInit & { timeoutMs?: number } = {},
): Promise<T> {
  const { timeoutMs = DEFAULT_TIMEOUT_MS, signal, ...init } = options

  // Abort if the caller cancels or the timeout passes.
  const timeoutSignal = AbortSignal.timeout(timeoutMs)
  const combinedSignal = signal ? AbortSignal.any([signal, timeoutSignal]) : timeoutSignal

  let response: Response
  try {
    response = await fetch(`${API_URL}/${path.replace(/^\/+/, '')}`, {
      ...init, signal: combinedSignal,
    })
  } catch (err) {
    if (signal?.aborted) throw err // caller cancelled on purpose
    if (timeoutSignal.aborted) {
      throw new ApiError(0, 'timeout', 'The server took too long to respond.')
    }
    // fetch() only throws for network-level failures (server down, CORS, offline).
    throw new ApiError(0, 'network_error', 'Cannot reach the Shiro server.')
  }

  const body: unknown = await response.json().catch(() => null)

  if (!response.ok) {
    const error = (body as ErrorBody | null)?.error
    throw new ApiError(
      response.status,
      error?.code ?? 'http_error',
      error?.message ?? `Request failed with status ${response.status}.`,
    )
  }

  return body as T
}
