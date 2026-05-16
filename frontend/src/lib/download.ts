import { pdfUrl, pptxUrl } from './api'

export async function downloadExport(
  presentationId: string,
  type: 'pptx' | 'pdf',
  filename: string,
): Promise<void> {
  const url = type === 'pptx' ? pptxUrl(presentationId) : pdfUrl(presentationId)
  const res = await fetch(url)

  if (!res.ok) {
    let detail = res.statusText
    try {
      const body = await res.json()
      detail = body.detail || detail
    } catch {
      const text = await res.text()
      if (text) detail = text
    }
    throw new Error(detail || 'Download failed')
  }

  const blob = await res.blob()
  const objectUrl = URL.createObjectURL(blob)
  const anchor = document.createElement('a')
  anchor.href = objectUrl
  anchor.download = filename
  document.body.appendChild(anchor)
  anchor.click()
  document.body.removeChild(anchor)
  URL.revokeObjectURL(objectUrl)
}

export function exportFilename(title: string, ext: 'pptx' | 'pdf') {
  const safe = title.replace(/[^\w\s-]/g, '').trim().replace(/\s+/g, '_') || 'presentation'
  return `${safe}${ext}`
}
