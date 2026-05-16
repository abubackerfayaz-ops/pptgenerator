export type PresentationMode =
  | 'academic'
  | 'startup_pitch'
  | 'corporate'
  | 'technical_seminar'
  | 'research_paper'
  | 'investor_pitch'

export type ThemeName = 'modern' | 'dark' | 'minimal' | 'academic' | 'corporate'

export type AgentStep =
  | 'research'
  | 'summarizer'
  | 'slide_planner'
  | 'visual'
  | 'speaker'
  | 'reviewer'
  | 'ppt_generation'
  | 'completed'
  | 'failed'

export type JobStatus = 'pending' | 'running' | 'completed' | 'failed'

export interface ChartSpec {
  slide_index: number
  chart_type: string
  title: string
  labels: string[]
  values: number[]
  unit?: string
}

export interface SlideItem {
  index: number
  layout: string
  title: string
  bullets: string[]
  speaker_notes: string
  speaking_points: string[]
  estimated_seconds: number
  source_urls: string[]
  needs_source: boolean
  confidence: number
  chart?: ChartSpec | null
}

export interface SourceItem {
  url: string
  title: string
  snippet: string
  cited_on_slide?: number | null
}

export interface JobResponse {
  job_id: string
  status: JobStatus
  current_step?: AgentStep | null
  progress: number
  message: string
  presentation_id?: string | null
  error?: string | null
}

export interface Presentation {
  id: string
  topic: string
  title: string
  mode: PresentationMode
  theme: ThemeName
  status: JobStatus
  slides: SlideItem[]
  sources: SourceItem[]
  review_summary: string
  pptx_path?: string | null
  pdf_path?: string | null
}

export interface PaginatedPresentations {
  items: Presentation[]
  total: number
  page: number
  limit: number
  pages: number
}

export interface GenerateOutline {
  title: string
  agenda: string[]
  key_points: string[]
  conclusion: string
  references: string[]
}

export interface VoiceAnalysis {
  confidence_score: number
  filler_word_count: number
  filler_words: string[]
  words_per_minute: number
  pacing_feedback: string
  suggestions: string[]
}
