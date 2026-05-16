from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt

from app.core.config import get_settings
from app.models.schemas import ChartSpec, SlideItem, SourceItem, ThemeName
from app.services.chart_service import render_chart

THEMES: dict[ThemeName, dict] = {
    ThemeName.MODERN: {"bg": (15, 23, 42), "accent": (99, 102, 241), "text": (248, 250, 252)},
    ThemeName.DARK: {"bg": (2, 6, 23), "accent": (139, 92, 246), "text": (241, 245, 249)},
    ThemeName.MINIMAL: {"bg": (255, 255, 255), "accent": (15, 23, 42), "text": (30, 41, 59)},
    ThemeName.ACADEMIC: {"bg": (248, 250, 252), "accent": (30, 64, 175), "text": (15, 23, 42)},
    ThemeName.CORPORATE: {"bg": (241, 245, 249), "accent": (3, 105, 161), "text": (15, 23, 42)},
}


def _storage() -> Path:
    path = Path(get_settings().storage_path) / "exports"
    path.mkdir(parents=True, exist_ok=True)
    return path


def _apply_slide_style(slide, theme: dict) -> None:
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = RGBColor(*theme["bg"])


def _add_title_block(slide, title: str, theme: dict, subtitle: str = "") -> None:
    box = slide.shapes.add_textbox(Inches(0.8), Inches(2.2), Inches(11.5), Inches(2))
    tf = box.text_frame
    p = tf.paragraphs[0]
    p.text = title
    p.font.size = Pt(36)
    p.font.bold = True
    p.font.color.rgb = RGBColor(*theme["text"])
    p.alignment = PP_ALIGN.LEFT
    if subtitle:
        p2 = tf.add_paragraph()
        p2.text = subtitle
        p2.font.size = Pt(18)
        p2.font.color.rgb = RGBColor(*theme["accent"])


def _add_bullets(slide, bullets: list[str], theme: dict) -> None:
    box = slide.shapes.add_textbox(Inches(0.9), Inches(1.6), Inches(11), Inches(5))
    tf = box.text_frame
    tf.word_wrap = True
    for i, bullet in enumerate(bullets):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = bullet
        p.level = 0
        p.font.size = Pt(20)
        p.font.color.rgb = RGBColor(*theme["text"])


def _add_notes(slide, notes: str) -> None:
    if not notes:
        return
    notes_slide = slide.notes_slide
    notes_slide.notes_text_frame.text = notes


def _add_chart(slide, chart: ChartSpec, presentation_id: str, theme: dict) -> None:
    chart_path = _storage() / presentation_id / f"chart_{chart.slide_index}.png"
    render_chart(chart, chart_path)
    slide.shapes.add_picture(str(chart_path), Inches(6.5), Inches(1.8), width=Inches(5.5))


def generate_pptx(
    *,
    presentation_id: str,
    title: str,
    topic: str,
    slides: list[SlideItem],
    sources: list[SourceItem],
    theme: ThemeName,
) -> Path:
    theme_colors = THEMES.get(theme, THEMES[ThemeName.MODERN])
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    # Title slide
    slide = prs.slides.add_slide(blank)
    _apply_slide_style(slide, theme_colors)
    _add_title_block(slide, title, theme_colors, subtitle=topic)

    # Agenda
    agenda = prs.slides.add_slide(blank)
    _apply_slide_style(agenda, theme_colors)
    _add_title_block(agenda, "Agenda", theme_colors)
    _add_bullets(agenda, [s.title for s in slides if s.layout not in ("title", "references")][:8], theme_colors)

    for item in slides:
        if item.layout in ("title", "agenda"):
            continue
        s = prs.slides.add_slide(blank)
        _apply_slide_style(s, theme_colors)
        _add_title_block(s, item.title, theme_colors)
        if item.bullets:
            _add_bullets(s, item.bullets, theme_colors)
        if item.chart:
            _add_chart(s, item.chart, presentation_id, theme_colors)
        _add_notes(s, item.speaker_notes)

    # References
    ref_slide = prs.slides.add_slide(blank)
    _apply_slide_style(ref_slide, theme_colors)
    _add_title_block(ref_slide, "References", theme_colors)
    refs = [f"{s.title} — {s.url}" for s in sources[:12]]
    if refs:
        _add_bullets(ref_slide, refs, theme_colors)

    out = _storage() / f"{presentation_id}.pptx"
    prs.save(str(out))
    return out
