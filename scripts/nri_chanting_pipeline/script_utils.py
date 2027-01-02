#!/usr/bin/env python3
"""Deterministic phonetic script transliteration helper for the 5-Level NRI Chanting Series.
Uses indic_transliteration.sanscript with Tamil->Telugu/Devanagari cleanup rules so zero stray
source-script glyphs appear in any target language output.
"""
from __future__ import annotations

import re
from indic_transliteration import sanscript
from indic_transliteration.sanscript import transliterate

# Normalize Tamil-exclusive letters before transliterating to Telugu or Devanagari
_TA_NORM_FOR_INDIC = str.maketrans({
    "ன": "ந",  # alveolar na -> dental na for Devanagari/Telugu
    "ற": "ர",  # alveolar ra -> ra (or trill)
    "ழ": "ல",  # approximation only if needed; fallback clean glyph
    "ஶ": "श",
})

# Keep Tamil ற/ழ nicely for IAST; normalize only for Devanagari/Telugu targets
_TA_FOR_DEVA_TE = str.maketrans({
    "ன": "ந",
    "ற": "ர",
    "ழ": "ல",
})


def translit_script(text: str, orig_lang: str, target_lang: str, existing_iast: str = "") -> str:
    """Return `text` rendered in `target_lang` script ('ta', 'hi', 'te', 'en')."""
    raw = str(text or "").strip()
    if not raw:
        return ""
    ol = (orig_lang or "sa").lower()
    tl = (target_lang or "en").lower()

    if tl == "en":
        if existing_iast and existing_iast.strip():
            return existing_iast.strip()
        src = sanscript.TAMIL if ol == "ta" else sanscript.DEVANAGARI
        return transliterate(raw, src, sanscript.IAST)

    if ol == tl:
        return raw
    if ol in ("sa", "hi") and tl == "hi":
        return raw

    if ol == "ta" and tl == "hi":
        cleaned = raw.translate(_TA_FOR_DEVA_TE)
        out = transliterate(cleaned, sanscript.TAMIL, sanscript.DEVANAGARI)
        return re.sub(r"[\u0b80-\u0bff]", "", out)

    if ol == "ta" and tl == "te":
        cleaned = raw.translate(_TA_FOR_DEVA_TE)
        out = transliterate(cleaned, sanscript.TAMIL, sanscript.TELUGU)
        return re.sub(r"[\u0b80-\u0bff]", "", out)

    if ol in ("sa", "hi") and tl == "ta":
        out = transliterate(raw, sanscript.DEVANAGARI, sanscript.TAMIL)
        return out.replace("।", "|").replace("॥", "||")

    if ol in ("sa", "hi") and tl == "te":
        return transliterate(raw, sanscript.DEVANAGARI, sanscript.TELUGU)

    return raw
