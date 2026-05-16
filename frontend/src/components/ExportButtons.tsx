import { useState } from 'react'
import { FileDown, Loader2 } from 'lucide-react'
import { downloadExport, exportFilename } from '../lib/download'

export function ExportButtons({
  presentationId,
  title,
  status,
}: {
  presentationId: string
  title: string
  status: string
}) {
  const [loading, setLoading] = useState<'pptx' | 'pdf' | null>(null)
  const [error, setError] = useState<string | null>(null)

  const ready = status === 'completed'

  async function handleDownload(type: 'pptx' | 'pdf') {
    setLoading(type)
    setError(null)
    try {
      await downloadExport(presentationId, type, exportFilename(title, type))
    } catch (e) {
      setError(e instanceof Error ? e.message : 'Download failed')
    } finally {
      setLoading(null)
    }
  }

  if (!ready) return null

  return (
    <div className="flex flex-col items-end gap-1">
      <div className="flex gap-2">
        <button
          type="button"
          onClick={() => handleDownload('pptx')}
          disabled={!!loading}
          className="btn-primary"
        >
          {loading === 'pptx' ? <Loader2 className="h-4 w-4 animate-spin" /> : <FileDown className="h-4 w-4" />}
          PPTX
        </button>
        <button
          type="button"
          onClick={() => handleDownload('pdf')}
          disabled={!!loading}
          className="btn-secondary inline-flex items-center gap-1"
        >
          {loading === 'pdf' ? <Loader2 className="h-4 w-4 animate-spin" /> : <FileDown className="h-4 w-4" />}
          PDF
        </button>
      </div>
      {error && <p className="text-xs text-red-400">{error}</p>}
    </div>
  )
}
