from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Callable

from . import __version__
from .i18n import Translator
from .midi_io import load_midi_events
from .models import NoteEvent
from .tabs import AssignmentResult, assign_notes, events_to_dict, render_ascii_tab
from .transcription import AudioTranscriptionResult, transcribe_audio
from .tuning import Tuning, get_tuning


@dataclass(frozen=True)
class ProcessResult:
    tab_path: Path | None
    json_path: Path | None
    midi_path: Path | None
    event_count: int
    note_count: int
    warnings: tuple[str, ...]
    tab_text: str
    assignment: AssignmentResult


def _is_midi(path: Path) -> bool:
    return path.suffix.lower() in {".mid", ".midi"}


def process_input(
    input_path: str | Path | None,
    output_dir: str | Path,
    *,
    translator: Translator | None = None,
    tuning_key: str = "standard",
    max_fret: int = 24,
    onset_threshold: float = 0.5,
    frame_threshold: float = 0.3,
    minimum_note_length_ms: float = 127.7,
    track_index: int | None = None,
    output_format: str = "all",
    save_midi: bool = True,
    demo_notes: tuple[NoteEvent, ...] | None = None,
    logger: Callable[[str], None] = print,
) -> ProcessResult:
    tr = translator or Translator()
    tuning: Tuning = get_tuning(tuning_key)
    output_directory = Path(output_dir).expanduser().resolve()
    output_directory.mkdir(parents=True, exist_ok=True)

    midi_path: Path | None = None
    source_label = tr.t("info.demo_source")

    if demo_notes is not None:
        notes = demo_notes
        stem = "demo"
    else:
        if not input_path:
            raise ValueError(tr.t("error.input_required"))
        source = Path(input_path).expanduser().resolve()
        if not source.is_file():
            raise FileNotFoundError(tr.t("error.file_not_found", path=source))
        source_label = str(source)
        stem = source.stem

        if _is_midi(source):
            logger(tr.t("info.loading_midi", path=source))
            notes = load_midi_events(source, track_index=track_index)
        else:
            logger(tr.t("info.transcribing", path=source))
            transcription: AudioTranscriptionResult = transcribe_audio(
                source,
                output_directory,
                onset_threshold=onset_threshold,
                frame_threshold=frame_threshold,
                minimum_note_length_ms=minimum_note_length_ms,
            )
            notes = transcription.notes
            if save_midi:
                midi_path = transcription.midi_path

    if not notes:
        raise ValueError(tr.t("error.no_notes"))

    logger(tr.t("info.analyzing", count=len(notes), tuning=tuning.display_name))
    assignment = assign_notes(notes, tuning, max_fret=max_fret)
    if not assignment.events:
        raise ValueError(tr.t("error.no_notes"))

    generated_at = datetime.now().astimezone().isoformat(timespec="seconds")
    tab_body = render_ascii_tab(assignment.events, tuning)
    header = [
        f"# {tr.t('app_name')} v{__version__}",
        f"# {tr.t('info.source')}: {source_label}",
        f"# {tr.t('info.tuning')}: {tuning.display_name}",
        f"# {tr.t('info.generated_at')}: {generated_at}",
        f"# {tr.t('info.tab_note')}",
        "",
    ]
    tab_text = "\n".join(header) + tab_body + "\n"

    tab_path: Path | None = None
    json_path: Path | None = None

    if output_format in {"txt", "all"}:
        tab_path = output_directory / f"{stem}.tab.txt"
        tab_path.write_text(tab_text, encoding="utf-8")
        logger(tr.t("info.wrote_tab", path=tab_path))

    if output_format in {"json", "all"}:
        json_path = output_directory / f"{stem}.tab.json"
        payload = events_to_dict(
            assignment.events,
            tuning=tuning,
            source=source_label,
            generated_at=generated_at,
        )
        json_path.write_text(
            json.dumps(payload, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        logger(tr.t("info.wrote_json", path=json_path))

    if midi_path is not None:
        logger(tr.t("info.wrote_midi", path=midi_path))

    for warning in assignment.warnings:
        logger(tr.t("info.warning_prefix", warning=warning))

    logger(
        tr.t(
            "info.done",
            events=len(assignment.events),
            notes=len(notes),
            output=output_directory,
        )
    )

    return ProcessResult(
        tab_path=tab_path,
        json_path=json_path,
        midi_path=midi_path,
        event_count=len(assignment.events),
        note_count=len(notes),
        warnings=assignment.warnings,
        tab_text=tab_text,
        assignment=assignment,
    )
