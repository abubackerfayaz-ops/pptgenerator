import re

from app.models.schemas import VoiceAnalyzeResponse

FILLERS = ["um", "uh", "like", "you know", "basically", "actually", "so"]


def analyze_transcript(transcript: str, slide_count: int = 1) -> VoiceAnalyzeResponse:
    words = re.findall(r"\b[\w']+\b", transcript.lower())
    word_count = len(words) or 1
    filler_found = []
    for f in FILLERS:
        count = len(re.findall(rf"\b{re.escape(f)}\b", transcript.lower()))
        if count:
            filler_found.extend([f] * count)
    filler_count = len(filler_found)

    # Estimate ~130 wpm for 2-min sample if no duration
    estimated_minutes = max(slide_count * 1.5, 2.0)
    wpm = word_count / estimated_minutes

    confidence = max(0.4, min(1.0, 1.0 - filler_count * 0.04 - max(0, wpm - 160) * 0.002))

    pacing = "Good pacing."
    if wpm > 170:
        pacing = "You speak quickly — pause between key points."
    elif wpm < 110:
        pacing = "Pace is slow — add energy on transitions."

    suggestions = []
    if filler_count > 3:
        suggestions.append("Reduce filler words with brief pauses instead.")
    if slide_count > 1 and word_count < slide_count * 40:
        suggestions.append("Expand explanations per slide for fuller delivery.")
    if not suggestions:
        suggestions.append("Strong delivery — practice opening and closing once more.")

    return VoiceAnalyzeResponse(
        confidence_score=round(confidence, 2),
        filler_word_count=filler_count,
        filler_words=list(set(filler_found))[:10],
        words_per_minute=round(wpm, 1),
        pacing_feedback=pacing,
        suggestions=suggestions,
    )
