"""User-interface language support (Italian / English).

Source strings in the code are English and wrapped in ``_()``. When the
active language is Italian, ``_()`` looks the English text up in the Italian
dictionary (``app.i18n_it``); otherwise it returns the English text unchanged.

Strings with variables use named placeholders and are formatted *after* the
lookup, e.g. ``_("Whisper engine updated to {version}.").format(version=v)``.

The language is read once at startup from QSettings (key ``ui/language``) and
only changes on the next launch. This module does not import Qt at module
level, so ``app.core`` can use ``_()`` without depending on a GUI runtime.
"""

from __future__ import annotations

from app.i18n_it import IT_TRANSLATIONS

SUPPORTED_LANGUAGES = ("it", "en")
DEFAULT_LANGUAGE = "it"

SETTINGS_ORGANIZATION = "Transcriber-LP"
SETTINGS_APPLICATION = "Transcriber-LP"
SETTINGS_KEY = "ui/language"

# Labels of the language menu entries: always shown in their own language.
LANGUAGE_LABELS = {
    "it": "Italiano",
    "en": "English",
}

_current_language = DEFAULT_LANGUAGE


def normalize_language(value) -> str:
    """Return a supported language code; anything invalid falls back to Italian."""
    if isinstance(value, str):
        code = value.strip().lower()
        if code in SUPPORTED_LANGUAGES:
            return code
    return DEFAULT_LANGUAGE


def set_language(language) -> str:
    """Set the active language (invalid values become the default). Returns it."""
    global _current_language
    _current_language = normalize_language(language)
    return _current_language


def current_language() -> str:
    return _current_language


def _settings():
    from PySide6.QtCore import QSettings

    return QSettings(SETTINGS_ORGANIZATION, SETTINGS_APPLICATION)


def load_saved_language() -> str:
    """Language saved in QSettings, normalized (default Italian)."""
    try:
        value = _settings().value(SETTINGS_KEY, DEFAULT_LANGUAGE)
    except Exception:
        return DEFAULT_LANGUAGE
    return normalize_language(value)


def save_language(language) -> str:
    """Persist the chosen language for the next launch. Returns the saved code."""
    code = normalize_language(language)
    settings = _settings()
    settings.setValue(SETTINGS_KEY, code)
    settings.sync()
    return code


def init_language_from_settings() -> str:
    """Read the saved language and make it active. Call before building the UI."""
    return set_language(load_saved_language())


def _(text: str) -> str:
    """Translate an English source string into the active language."""
    if _current_language == "it":
        return IT_TRANSLATIONS.get(text, text)
    return text


def N_(text: str) -> str:
    """Mark a string for translation without translating it yet.

    Used for module-level constants: they are evaluated at import time, before
    the language is set, so they keep the English source and are passed
    through ``_()`` where they are displayed.
    """
    return text
