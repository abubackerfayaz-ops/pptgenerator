import type { PresentationMode, ThemeName } from './types'

export const MODE_LABELS: Record<PresentationMode, string> = {
  academic: 'Academic',
  startup_pitch: 'Startup Pitch',
  corporate: 'Corporate',
  technical_seminar: 'Technical Seminar',
  research_paper: 'Research Paper',
  investor_pitch: 'Investor Pitch',
}

export const THEME_LABELS: Record<ThemeName, string> = {
  modern: 'Modern',
  dark: 'Dark',
  minimal: 'Minimal',
  academic: 'Academic',
  corporate: 'Corporate',
}

export const THEME_SWATCHES: Record<ThemeName, string> = {
  modern: 'linear-gradient(135deg, #6366f1, #8b5cf6)',
  dark: 'linear-gradient(135deg, #020617, #1e293b)',
  minimal: 'linear-gradient(135deg, #f8fafc, #e2e8f0)',
  academic: 'linear-gradient(135deg, #1e40af, #dbeafe)',
  corporate: 'linear-gradient(135deg, #0369a1, #e0f2fe)',
}

export function formatStatus(status: string): string {
  return status.charAt(0).toUpperCase() + status.slice(1)
}
