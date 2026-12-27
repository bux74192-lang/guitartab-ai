from __future__ import annotations

import json
import locale
from pathlib import Path
from typing import Any

LOCALES_DIR = Path(__file__).resolve().parent / "locales"

SUPPORTED_LANGUAGES: dict[str, str] = {
    "en": "English",
    "zh-TW": "繁體中文",
    "zh-CN": "简体中文",
    "ja": "日本語",
}


def normalize_language(language: str | None) -> str:
    if not language:
        return detect_language()

    value = language.strip().replace("_", "-").lower()
    if value in SUPPORTED_LANGUAGES:
        return value

    if value.startswith("zh"):
        if any(token in value for token in ("tw", "hk", "mo", "hant")):
            return "zh-TW"
        return "zh-CN"
    if value.startswith("ja"):
        return "ja"
    if value.startswith("en"):
        return "en"
    return "en"


def detect_language() -> str:
    try:
        current = locale.getlocale()[0] or ""
    except Exception:
        current = ""
    return normalize_language(current)


def detect_language_from_argv(argv: list[str] | None = None) -> str:
    import sys

    args = list(sys.argv[1:] if argv is None else argv)
    for index, arg in enumerate(args):
        if arg in ("--lang", "-l") and index + 1 < len(args):
            return normalize_language(args[index + 1])
        if arg.startswith("--lang="):
            return normalize_language(arg.split("=", 1)[1])
    return detect_language()


class Translator:
    def __init__(self, language: str | None = None) -> None:
        self.language = normalize_language(language)
        self._data = self._load(self.language)
        self._fallback = self._load("en")

    @staticmethod
    def _load(language: str) -> dict[str, str]:
        path = LOCALES_DIR / f"{language}.json"
        with path.open("r", encoding="utf-8") as handle:
            data = json.load(handle)
        if not isinstance(data, dict):
            raise ValueError(f"Invalid locale file: {path}")
        return {str(key): str(value) for key, value in data.items()}

    def t(self, key: str, **kwargs: Any) -> str:
        value = self._data.get(key) or self._fallback.get(key) or key
        if kwargs:
            try:
                value = value.format(**kwargs)
            except KeyError:
                # Missing formatting variables should not break CLI output.
                pass
        return value
