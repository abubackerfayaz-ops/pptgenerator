import type {
  GenerateOutline,
  JobResponse,
  PaginatedPresentations,
  Presentation,
  PresentationMode,
  ThemeName,
  VoiceAnalysis,
} from './types'

const API_BASE = import.meta.env.VITE_API_URL || ''
const TIMEOUT_MS = 180_000
const MAX_RETRIES = 2

class ApiError extends Error {
  status: number
  constructor(message: string, status: number) {
    super(message)
    this.name = 'ApiError'
    this.status = status
  }
}

async function sleep(ms: number) {
  return new Promise((r) => setTimeout(r, ms))
}

async function request<T>(path: string, options?: RequestInit, attempt = 0): Promise<T> {
  const controller = new AbortController()
  const timer = setTimeout(() => controller.abort(), TIMEOUT_MS)

  try {
    const res = await fetch(`${API_BASE}${path}`, {
      ...options,
      signal: controller.signal,
      headers: {
        'Content-Type': 'application/json',
        ...options?.headers,
      },
    })

    if (!res.ok) {
      const errText = await res.text()
      let message = errText || res.statusText
      try {
        const parsed = JSON.parse(errText) as { detail?: string }
        if (parsed.detail) message = parsed.detail
      } catch {
        /* plain text error */
      }
      if (res.status >= 500 && attempt < MAX_RETRIES) {
        await sleep(500 * (attempt + 1))
        return request<T>(path, options, attempt + 1)
      }
      throw new ApiError(message, res.status)
    }
    return res.json() as Promise<T>
  } catch (e) {
    if (e instanceof ApiError) throw e
    if (attempt < MAX_RETRIES) {
      await sleep(500 * (attempt + 1))
      return request<T>(path, options, attempt + 1)
    }
    throw e
  } finally {
    clearTimeout(timer)
  }
}

export function generateOutline(topic: string) {
  return request<GenerateOutline>('/generate', {
    method: 'POST',
    body: JSON.stringify({ topic: topic.trim() }),
  })
}

export function startResearch(body: {
  topic: string
  mode: PresentationMode
  theme: ThemeName
  title?: string
}) {
  return request<JobResponse>('/api/v1/research', {
    method: 'POST',
    body: JSON.stringify(body),
  })
}

export function getJob(jobId: string) {
  return request<JobResponse>(`/api/v1/jobs/${jobId}`)
}

export function listPresentations(params?: { page?: number; limit?: number; q?: string }) {
  const sp = new URLSearchParams()
  if (params?.page) sp.set('page', String(params.page))
  if (params?.limit) sp.set('limit', String(params.limit))
  if (params?.q) sp.set('q', params.q)
  const qs = sp.toString()
  return request<PaginatedPresentations>(`/api/v1/presentations${qs ? `?${qs}` : ''}`)
}

/** @deprecated Use listPresentations for pagination */
export async function listPresentationsAll(limit = 50) {
  const data = await listPresentations({ page: 1, limit })
  return data.items
}

export function getPresentation(id: string) {
  return request<Presentation>(`/api/v1/presentations/${id}`)
}

export function pptxUrl(id: string) {
  return `${API_BASE}/api/v1/presentations/${id}/export/pptx`
}

export function pdfUrl(id: string) {
  return `${API_BASE}/api/v1/presentations/${id}/export/pdf`
}

export function analyzeVoice(transcript: string, slideCount: number) {
  return request<VoiceAnalysis>('/api/v1/voice/analyze', {
    method: 'POST',
    body: JSON.stringify({ transcript, slide_count: slideCount }),
  })
}

export function deletePresentation(id: string) {
  return request<{ ok: boolean }>(`/api/v1/presentations/${id}`, { method: 'DELETE' })
}

export function getHealth() {
  return request<{ status: string; database: string; queue: string; worker_mode: string }>('/health')
}
