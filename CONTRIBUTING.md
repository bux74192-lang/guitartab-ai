# Contributing to GuitarTab AI

Thank you for helping improve GuitarTab AI. This project is experimental and welcomes code, tests, documentation, translations, issue reports, and evaluation data.

## Before you start

1. Search existing issues and pull requests to avoid duplicate work.
2. For a large feature, open an issue first so the direction can be discussed.
3. Do not upload copyrighted audio, paid tabs, fan-group-only material, or bypass instructions for paywalls/DRM.
4. Keep generated test recordings and example outputs clearly licensed or use your own recordings.

## Development setup

```bash
git clone https://github.com/bux74192-lang/guitartab-ai.git
cd guitartab-ai

python -m venv .venv
# Windows PowerShell
.\.venv\Scripts\Activate.ps1
# macOS/Linux
source .venv/bin/activate

python -m pip install --upgrade pip
pip install -e ".[transcribe,dev]"
pytest
```

If you do not need the audio ML model, `pip install -e ".[dev]"` installs the core and test dependencies.

## Useful commands

```bash
# Run tests
pytest

# Run the built-in demo
guitartab-ai --demo --lang en

# Check the CLI help
guitartab-ai --help

# Launch the GUI
guitartab-ai-gui
```

## Code guidelines

- Keep the core pipeline importable without optional ML dependencies.
- Put user-facing strings in locale JSON files instead of hard-coding them in CLI/GUI code.
- Add tests for string/fret assignment, MIDI loading, i18n, and CLI behavior.
- Prefer small, focused pull requests.
- Do not commit generated `output/` files, virtual environments, or model files.

## Adding or updating a language

1. Copy `src/guitartab_ai/locales/en.json` to `src/guitartab_ai/locales/<language-code>.json`.
2. Translate every value while preserving JSON keys and `{placeholder}` names.
3. Add the code and native language name to `SUPPORTED_LANGUAGES` in `src/guitartab_ai/i18n.py`.
4. Run `pytest`; the locale test verifies that every language has the same keys as English.
5. Add a README language link when appropriate.

Language codes should follow common BCP 47-style tags, such as `zh-TW`, `zh-CN`, `ja`, `ko`, or `es`.

## Pull request checklist

- [ ] Tests pass locally with `pytest`.
- [ ] New behavior has tests or a clear manual verification path.
- [ ] User-facing text is localized.
- [ ] README or docs are updated when behavior changes.
- [ ] No copyrighted or access-restricted material is included.
- [ ] The PR description explains the problem, solution, and any limitations.

## Reporting bugs

Please use the bug report issue template and include:

- Operating system and Python version.
- Package version or commit hash.
- Input type: audio or MIDI, including format and duration.
- Tuning and CLI options.
- Error message and traceback.
- Whether the issue reproduces with `--demo`.

Do not attach private recordings or files containing personal information unless necessary and clearly authorized.
