# GuitarTab AI

**Open-source audio/MIDI to guitar tablature, with a multilingual interface.**

GuitarTab AI turns a guitar recording or MIDI file into readable ASCII tablature and structured JSON. It is designed as a transparent, community-improvable alternative to closed “upload and pay for the tab” services.

> **Respect creators and copyright.** Use only audio you own, have permission to process, or are legally allowed to transcribe. This project does **not** bypass paywalls, fan-group gates, DRM, login requirements, or other access controls. Tablature is an approximate transcription aid, not a substitute for the original work, permission, or a licensed score.

[![CI](https://github.com/bux74192-lang/guitartab-ai/actions/workflows/ci.yml/badge.svg)](https://github.com/bux74192-lang/guitartab-ai/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/)

简体中文 · [繁體中文](README.zh-TW.md)

## Why this project exists

Many guitar videos and covers do not include tabs, and some creators require membership, fan-group access, or paid downloads before sharing them. GuitarTab AI is an experimental open-source tool for people who want to analyze audio they can already access and learn from it.

The first version focuses on a reliable local workflow:

1. Read an audio file or MIDI file.
2. For audio, use [Spotify Basic Pitch](https://github.com/spotify/basic-pitch) to detect notes.
3. Assign notes to guitar strings and frets with a heuristic beam search.
4. Export ASCII tablature and JSON.
5. Switch the interface between English, 繁體中文, 简体中文, and 日本語.

## Features

- 🎸 Standard, Drop D, half-step down, Drop C, DADGAD, and Open G tunings.
- 🎵 Audio input through Basic Pitch, plus MIDI input.
- 📄 ASCII `.tab.txt` output and machine-readable `.tab.json`.
- 🖥️ Command-line interface and a built-in Tkinter graphical interface.
- 🌍 Multilingual UI: English, Traditional Chinese, Simplified Chinese, Japanese.
- 🧪 Built-in demo so the tab-generation pipeline can be tested without a model download.
- 🔌 Modular pipeline: transcription, MIDI loading, fingering assignment, rendering, and i18n are separate.

## Quick start

### 1. Install

Python **3.10–3.12** is recommended for the audio transcription stack. The MIDI-to-tab core can also run on newer Python versions when its dependencies are available.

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
```

If you only want MIDI-to-tab conversion and tests, install the smaller core dependencies:

```bash
pip install -e ".[dev]"
```

### 2. Try the built-in demo

```bash
guitartab-ai --demo --lang en
```

The demo writes `output/demo.tab.txt` and `output/demo.tab.json`.

### 3. Convert a file

```bash
# Audio: requires the [transcribe] extra
guitartab-ai my_guitar_cover.mp3 --lang zh-TW --tuning standard

# MIDI: no ML model required
guitartab-ai my_song.mid --tuning drop-d

# Choose an output folder and format
guitartab-ai solo.wav -o ./tabs --format all

# Launch the graphical interface
guitartab-ai-gui
```

Useful options:

```bash
guitartab-ai --help
guitartab-ai solo.wav --onset-threshold 0.4 --frame-threshold 0.25
guitartab-ai song.mid --track 0 --max-fret 22
```

## Example output

The exact layout depends on the detected notes and tuning. Example from the built-in demo:

```text
E4|-0-|-1-|-3-|-0-|---|---|-0-|
B3|---|---|---|---|-3-|-1-|-1-|
G3|---|---|---|---|---|---|-0-|
D3|---|---|---|---|---|---|---|
A2|---|---|---|---|---|---|-3-|
E2|---|---|---|---|---|---|---|
```

The final column is a C-major chord. The demo uses note onsets rather than quantized measures, so the columns are not fixed-duration beats.

For chords, multiple strings are filled in the same column. JSON output includes timing, MIDI pitch, string index, fret, note name, velocity, and octave-shift information.

## How it works

```text
Audio file
   │
   ▼
Spotify Basic Pitch ──► note events (start, end, pitch, velocity)
   │
   ▼
MIDI file ───────────► same note-event model
   │
   ▼
Pitch fitting + onset grouping
   │
   ▼
Beam search over string/fret assignments
   │
   ├──► ASCII tablature (.tab.txt)
   └──► Structured data (.tab.json)
```

The fingering algorithm prefers:

- playable chord shapes with distinct strings;
- small fret and string spans;
- open strings where reasonable;
- smooth movement between hand positions;
- lower movement cost for repeated positions.

This is a practical heuristic, not a professional engraving or fingering model.

## Current limitations

- Basic Pitch works best with clear, mostly solo guitar recordings.
- Chords, distortion, drums, vocals, reverb, and multiple instruments can produce extra or missing notes.
- The current ASCII renderer is event-based and is not a beat-quantized measure editor.
- Guitar Pro, MusicXML, PDF, and MIDI export from the generated fingering are not implemented yet.
- The model does not understand slides, bends, hammer-ons, pull-offs, vibrato, palm muting, or strumming direction in detail.
- Audio/video URL extraction is intentionally not included in the first release. Users should process files they have the right to use.

## Roadmap

- [ ] MusicXML and Guitar Pro-compatible export.
- [ ] Beat/measure quantization using MIDI tempo and time signatures.
- [ ] Better chord recognition and strum direction.
- [ ] Techniques: hammer-on, pull-off, slide, bend, vibrato, palm mute.
- [ ] Optional local audio/video URL import with rights confirmation.
- [ ] Browser extension or local web UI.
- [ ] More tunings and alternate capo support.
- [ ] Evaluation dataset and benchmark for string/fret assignment.
- [ ] More translations.

## Contributing

Issues, pull requests, translations, test recordings, and algorithm experiments are welcome. Please read [CONTRIBUTING.md](CONTRIBUTING.md) before submitting a change.

To add a language:

1. Copy `src/guitartab_ai/locales/en.json`.
2. Translate the values while keeping JSON keys unchanged.
3. Add the language code and native name to `SUPPORTED_LANGUAGES` in `src/guitartab_ai/i18n.py`.
4. Add a README language link if appropriate.
5. Run `pytest`.

## Security

Please report vulnerabilities privately according to [SECURITY.md](SECURITY.md).

## License

Released under the [MIT License](LICENSE).

## Acknowledgements

- [Spotify Basic Pitch](https://github.com/spotify/basic-pitch) for open-source audio-to-MIDI transcription.
- [pretty_midi](https://github.com/craffel/pretty-midi) for MIDI reading.
- The guitar and open-source music-notation communities.
