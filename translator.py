"""
Translation backends and Text-to-Speech engine for CodeAlpha Language Translation Tool.
Includes deep-translator Google Translator, official fallback endpoints, and Microsoft Translator.
"""

import io
import uuid
from typing import Dict, Optional, Tuple

import requests

LANGUAGES: Dict[str, str] = {
    "Auto Detect": "auto",
    "English": "en",
    "Urdu": "ur",
    "Hindi": "hi",
    "Arabic": "ar",
    "Spanish": "es",
    "French": "fr",
    "German": "de",
    "Italian": "it",
    "Portuguese": "pt",
    "Russian": "ru",
    "Chinese (Simplified)": "zh-CN",
    "Japanese": "ja",
    "Korean": "ko",
    "Turkish": "tr",
    "Persian": "fa",
    "Bengali": "bn",
    "Punjabi": "pa",
    "Indonesian": "id",
    "Dutch": "nl",
    "Greek": "el",
    "Swedish": "sv",
    "Polish": "pl",
    "Thai": "th",
    "Vietnamese": "vi",
}

# Reverse mapping for detected codes back to readable language names
CODE_TO_LANGUAGE: Dict[str, str] = {
    code.lower(): name for name, code in LANGUAGES.items() if code != "auto"
}
# Extra aliases for code detection
CODE_TO_LANGUAGE.update({
    "zh": "Chinese (Simplified)",
    "zh-cn": "Chinese (Simplified)",
    "zh-hans": "Chinese (Simplified)",
})

# Microsoft Azure Translator specific language code mapping
MS_CODE_MAP = {
    "zh-CN": "zh-Hans",
}

# gTTS language code mapping adjustments
TTS_CODE_MAP = {
    "zh-CN": "zh-CN",
    "pa": "pa",
    "pt": "pt",
}


def translate_google_direct(text: str, source: str, target: str) -> Tuple[str, Optional[str]]:
    """
    Direct Google Translate client endpoint fallback.
    Resilient against 429 rate limits and extracts detected source language.
    """
    url = "https://translate.googleapis.com/translate_a/single"
    params = {
        "client": "gtx",
        "sl": source,
        "tl": target,
        "dt": "t",
        "q": text,
    }
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/124.0.0.0 Safari/537.36"
        )
    }
    resp = requests.get(url, params=params, headers=headers, timeout=15)
    resp.raise_for_status()
    data = resp.json()

    # Concatenate all sentence segments
    translated_text = "".join(segment[0] for segment in data[0] if segment and segment[0])

    detected_code = None
    if len(data) > 2 and isinstance(data[2], str):
        detected_code = data[2]

    return translated_text, detected_code


def translate_google(text: str, source: str, target: str) -> Tuple[str, Optional[str]]:
    """
    Translate text using deep-translator with automatic fallback to direct endpoint.
    """
    try:
        from deep_translator import GoogleTranslator
        from deep_translator.exceptions import TooManyRequests

        try:
            gt = GoogleTranslator(source=source, target=target)
            translated = gt.translate(text)
            return translated, None
        except TooManyRequests:
            # Fallback to direct client API when scraping endpoint is rate-limited
            return translate_google_direct(text, source, target)
    except Exception:
        # Fallback for network or library issues
        return translate_google_direct(text, source, target)


def translate_microsoft(
    text: str, source: str, target: str, key: str, region: str
) -> Tuple[str, Optional[str]]:
    """Translate text using official Microsoft Azure Translator Cognitive Services API."""
    endpoint = "https://api.cognitive.microsofttranslator.com/translate"
    params = {"api-version": "3.0", "to": MS_CODE_MAP.get(target, target)}
    if source != "auto":
        params["from"] = MS_CODE_MAP.get(source, source)

    headers = {
        "Ocp-Apim-Subscription-Key": key,
        "Ocp-Apim-Subscription-Region": region or "global",
        "Content-type": "application/json",
        "X-ClientTraceId": str(uuid.uuid4()),
    }
    resp = requests.post(
        endpoint, params=params, headers=headers, json=[{"text": text}], timeout=20
    )
    resp.raise_for_status()
    result_json = resp.json()

    translated_text = result_json[0]["translations"][0]["text"]
    detected_code = None
    if "detectedLanguage" in result_json[0]:
        detected_code = result_json[0]["detectedLanguage"].get("language")

    return translated_text, detected_code


def translate(
    text: str,
    source: str,
    target: str,
    engine: str = "Google",
    ms_key: str = "",
    ms_region: str = "",
) -> Tuple[str, Optional[str]]:
    """
    Main entry point for translation.
    Returns a tuple of (translated_text, detected_language_code).
    """
    clean_text = text.strip()
    if not clean_text:
        return "", None

    if engine == "Microsoft" and ms_key.strip():
        return translate_microsoft(clean_text, source, target, ms_key.strip(), ms_region.strip())

    return translate_google(clean_text, source, target)


def text_to_speech(text: str, lang: str) -> bytes:
    """
    Convert text to speech audio bytes using gTTS.
    Handles language code mapping and graceful error raising.
    """
    clean_text = text.strip()
    if not clean_text:
        raise ValueError("Cannot synthesize audio for empty text.")

    from gtts import gTTS
    from gtts.lang import tts_langs

    # Map language code
    normalized_lang = TTS_CODE_MAP.get(lang, lang.split("-")[0].lower())

    # Check language availability
    try:
        available_langs = tts_langs()
        if normalized_lang not in available_langs:
            # Fall back to base 2-letter language code if available
            base_lang = normalized_lang.split("-")[0]
            if base_lang in available_langs:
                normalized_lang = base_lang
            else:
                raise ValueError(
                    f"Text-to-Speech is not currently supported for language code '{lang}'."
                )
    except Exception as exc:
        if isinstance(exc, ValueError):
            raise exc
        # If tts_langs query fails, proceed and let gTTS attempt conversion

    buf = io.BytesIO()
    tts = gTTS(text=clean_text, lang=normalized_lang, slow=False)
    tts.write_to_fp(buf)
    return buf.getvalue()
