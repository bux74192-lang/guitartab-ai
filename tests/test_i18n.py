import json
from pathlib import Path

from guitartab_ai.i18n import SUPPORTED_LANGUAGES, Translator, normalize_language

LOCALES = Path(__file__).resolve().parents[1] / "src" / "guitartab_ai" / "locales"


def test_all_locales_have_same_keys_as_english():
    english = json.loads((LOCALES / "en.json").read_text(encoding="utf-8"))
    for language in SUPPORTED_LANGUAGES:
        data = json.loads((LOCALES / f"{language}.json").read_text(encoding="utf-8"))
        assert set(data) == set(english), language


def test_normalize_language():
    assert normalize_language("zh_TW") == "zh-TW"
    assert normalize_language("zh-HK") == "zh-TW"
    assert normalize_language("zh-CN") == "zh-CN"
    assert normalize_language("ja-JP") == "ja"
    assert normalize_language("fr-FR") == "en"


def test_translator_formats_values():
    tr = Translator("zh-TW")
    text = tr.t("info.wrote_tab", path="demo.txt")
    assert "demo.txt" in text
    assert "已寫入" in text


def test_missing_key_falls_back_to_key():
    tr = Translator("en")
    assert tr.t("does.not.exist") == "does.not.exist"
