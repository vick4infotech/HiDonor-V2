from __future__ import annotations

import re


MAX_INPUT_CHARS = 200_000


def clamp_text(text: str, max_chars: int = MAX_INPUT_CHARS) -> str:
    """Clamp text to a safe maximum length."""
    if len(text) <= max_chars:
        return text
    return text[:max_chars]


def strip_control_chars(text: str) -> str:
    """Remove control characters that can confuse tokenizers and logs."""
    return re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", " ", text)


def safe_user_content(text: str) -> str:
    """Prepare user-provided content for prompts.

    This does not "solve" prompt injection (nothing fully does),
    but it reduces accidental instruction-following by:
    - clamping length
    - stripping control chars
    - clearly delimiting untrusted content
    """
    text = strip_control_chars(clamp_text(text))
    return f"<UNTRUSTED_USER_CONTENT>\n{text}\n</UNTRUSTED_USER_CONTENT>"
