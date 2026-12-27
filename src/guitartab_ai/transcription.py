from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from .models import NoteEvent


class TranscriptionError(RuntimeError):
    """Base class for audio transcription failures."""


class DependencyMissingError(TranscriptionError):
    """Raised when the optional audio transcription dependencies are absent."""


@dataclass(frozen=True)
class AudioTranscriptionResult:
    notes: tuple[NoteEvent, ...]
    midi_path: Path
    source_path: Path


def transcribe_audio(
    audio_path: str | Path,
    output_dir: str | Path,
    *,
    onset_threshold: float = 0.5,
    frame_threshold: float = 0.3,
    minimum_note_length_ms: float = 127.7,
) -> AudioTranscriptionResult:
    """Transcribe an audio file to MIDI notes with Spotify Basic Pitch.

    Basic Pitch is an optional dependency because its ML stack is large.
    Install it with ``pip install "guitartab-ai[transcribe]"``.
    """
    source = Path(audio_path).expanduser().resolve()
    if not source.is_file():
        raise FileNotFoundError(f"Audio file not found: {source}")

    output_directory = Path(output_dir).expanduser().resolve()
    output_directory.mkdir(parents=True, exist_ok=True)
    midi_path = output_directory / f"{source.stem}.mid"

    try:
        from basic_pitch import ICASSP_2022_MODEL_PATH
        from basic_pitch.inference import predict
    except ImportError as exc:
        raise DependencyMissingError(
            "Audio transcription requires Basic Pitch. "
            'Install it with: pip install "guitartab-ai[transcribe]"'
        ) from exc

    try:
        _model_output, midi_data, note_events = predict(
            str(source),
            model_or_model_path=ICASSP_2022_MODEL_PATH,
            onset_threshold=onset_threshold,
            frame_threshold=frame_threshold,
            minimum_note_length=minimum_note_length_ms,
        )
        midi_data.write(str(midi_path))
    except Exception as exc:  # noqa: BLE001 - CLI should show a friendly error.
        raise TranscriptionError(f"Basic Pitch failed to transcribe {source}: {exc}") from exc

    notes = tuple(
        NoteEvent(
            start=float(start),
            end=float(end),
            pitch=int(pitch),
            velocity=float(velocity),
        )
        for start, end, pitch, velocity, _pitch_bends in note_events
    )

    if not notes:
        raise TranscriptionError(
            "No notes were detected. Try a cleaner recording, a solo instrument, "
            "or lower the onset/frame thresholds."
        )

    return AudioTranscriptionResult(
        notes=notes,
        midi_path=midi_path,
        source_path=source,
    )
