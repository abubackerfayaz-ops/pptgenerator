import json
import logging
import re
from typing import Any

from app.core.config import get_settings

logger = logging.getLogger(__name__)

# Prefer current models; 2.0 flash often hits free-tier quota (429).
GEMINI_MODELS = (
    "gemini-2.5-flash",
    "gemini-2.5-flash-lite",
    "gemini-flash-latest",
    "gemini-flash-lite-latest",
    "gemini-2.0-flash",
    "gemini-2.0-flash-lite",
)


def _extract_json(text: str) -> Any:
    text = (text or "").strip()
    if not text:
        raise ValueError("Empty response from Gemini")
    if text.startswith("```"):
        text = re.sub(r"^```(?:json)?\s*", "", text)
        text = re.sub(r"\s*```$", "", text)
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        fenced = re.search(r"```(?:json)?\s*(\{[\s\S]*\})\s*```", text)
        if fenced:
            return json.loads(fenced.group(1))
        obj = re.search(r"\{[\s\S]*\}", text)
        if obj:
            return json.loads(obj.group(0))
        raise


def _configure_genai():
    import google.generativeai as genai

    settings = get_settings()
    if not settings.gemini_api_key:
        raise ValueError(
            "GEMINI_API_KEY is not set. Add it to backend/.env and restart the server."
        )
    genai.configure(api_key=settings.gemini_api_key)
    return genai


def _model_chain() -> tuple[str, ...]:
    preferred = get_settings().gemini_model.strip()
    if preferred and preferred not in GEMINI_MODELS:
        return (preferred, *GEMINI_MODELS)
    if preferred:
        return (preferred, *(m for m in GEMINI_MODELS if m != preferred))
    return GEMINI_MODELS


def generate_json(prompt: str, system: str = "") -> Any:
    genai = _configure_genai()
    full_prompt = f"{system}\n\n{prompt}" if system else prompt
    errors: list[str] = []
    models = _model_chain()

    for model_name in models:
        try:
            model = genai.GenerativeModel(model_name)
            response = model.generate_content(
                full_prompt,
                generation_config={"response_mime_type": "application/json"},
            )
            raw = response.text or ""
            logger.info("Gemini success with model %s", model_name)
            return _extract_json(raw)
        except (json.JSONDecodeError, ValueError) as exc:
            errors.append(f"{model_name}: invalid JSON ({exc})")
            logger.warning("Gemini model %s returned invalid JSON", model_name)
            continue
        except Exception as exc:
            err = str(exc)
            errors.append(f"{model_name}: {err[:120]}")
            logger.warning("Gemini model %s failed: %s", model_name, err[:200])
            if "429" in err or "quota" in err.lower() or "RESOURCE_EXHAUSTED" in err:
                continue
            if "404" in err or "not found" in err.lower():
                continue

    hint = (
        "Check https://aistudio.google.com/apikey — enable billing or wait for quota reset. "
        f"Tried models: {', '.join(models)}."
    )
    raise RuntimeError(f"All Gemini models failed. {hint} Last errors: {' | '.join(errors[-2:])}")


def generate_text(prompt: str, system: str = "") -> str:
    genai = _configure_genai()
    full_prompt = f"{system}\n\n{prompt}" if system else prompt
    for model_name in _model_chain():
        try:
            model = genai.GenerativeModel(model_name)
            response = model.generate_content(full_prompt)
            text = (response.text or "").strip()
            if text:
                return text
        except Exception as exc:
            logger.warning("Gemini text %s failed: %s", model_name, exc)
    raise RuntimeError("Gemini text generation failed on all models.")


def is_configured() -> bool:
    return bool(get_settings().gemini_api_key.strip())
