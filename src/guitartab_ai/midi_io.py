from __future__ import annotations

from pathlib import Path

from .models import NoteEvent


def load_midi_events(
    midi_path: str | Path,
    *,
    track_index: int | None = None,
) -> tuple[NoteEvent, ...]:
    """Load note events from a MIDI file.

    By default all instruments/tracks are merged. Use ``track_index`` to load
    one specific track.
    """
    path = Path(midi_path).expanduser().resolve()
    if not path.is_file():
        raise FileNotFoundError(f"MIDI file not found: {path}")

    try:
        import pretty_midi
    except ImportError as exc:
        raise ImportError(
            "MIDI support requires pretty_midi. Install the package normally "
            "or run: pip install pretty_midi"
        ) from exc

    try:
        midi = pretty_midi.PrettyMIDI(str(path))
    except Exception as exc:  # noqa: BLE001
        raise ValueError(f"Could not read MIDI file {path}: {exc}") from exc

    if track_index is not None:
        if track_index < 0 or track_index >= len(midi.instruments):
            raise IndexError(
                f"Track index {track_index} is out of range. "
                f"The file has {len(midi.instruments)} track(s)."
            )
        instruments = [midi.instruments[track_index]]
    else:
        instruments = midi.instruments

    notes: list[NoteEvent] = []
    for instrument in instruments:
        for note in instrument.notes:
            notes.append(
                NoteEvent(
                    start=float(note.start),
                    end=float(note.end),
                    pitch=int(note.pitch),
                    velocity=float(note.velocity) / 127.0,
                )
            )

    notes.sort(key=lambda item: (item.start, item.pitch))
    if not notes:
        raise ValueError("The selected MIDI track contains no notes.")
    return tuple(notes)
