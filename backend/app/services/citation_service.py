from app.models.schemas import SlideItem, SourceItem


def attach_citations(slides: list[SlideItem], sources: list[SourceItem]) -> list[SlideItem]:
    """Map source URLs to slides that reference external facts."""
    urls = [s.url for s in sources if s.url]
    if not urls:
        return slides
    updated: list[SlideItem] = []
    for slide in slides:
        if slide.layout in ("references", "title", "agenda"):
            updated.append(slide)
            continue
        if not slide.source_urls and slide.bullets:
            slide = slide.model_copy(update={"source_urls": urls[:2]})
        updated.append(slide)
    return updated
