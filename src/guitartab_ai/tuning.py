from __future__ import annotations

from dataclasses import dataclass

NOTE_NAMES = ("C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B")


def note_name(midi_pitch: int) -> str:
    """Return a scientific pitch name such as ``E4`` for MIDI 64."""
    pitch = int(midi_pitch)
    return f"{NOTE_NAMES[pitch % 12]}{pitch // 12 - 1}"


@dataclass(frozen=True)
class Tuning:
    key: str
    display_name: str
    #: Open-string MIDI notes from the thickest/lowest string to the thinnest.
    low_to_high: tuple[int, ...]

    @property
    def high_to_low(self) -> tuple[int, ...]:
        return tuple(reversed(self.low_to_high))

    @property
    def labels_high_to_low(self) -> tuple[str, ...]:
        return tuple(note_name(pitch) for pitch in self.high_to_low)


TUNINGS: dict[str, Tuning] = {
    "standard": Tuning(
        "standard",
        "Standard EADGBE",
        (40, 45, 50, 55, 59, 64),
    ),
    "drop-d": Tuning(
        "drop-d",
        "Drop D (DADGBE)",
        (38, 45, 50, 55, 59, 64),
    ),
    "half-step-down": Tuning(
        "half-step-down",
        "Half step down (Eb Ab Db Gb Bb Eb)",
        (39, 44, 49, 54, 58, 63),
    ),
    "drop-c": Tuning(
        "drop-c",
        "Drop C (CGCFAD)",
        (36, 43, 48, 53, 58, 63),
    ),
    "dadgad": Tuning(
        "dadgad",
        "DADGAD",
        (38, 45, 50, 55, 57, 62),
    ),
    "open-g": Tuning(
        "open-g",
        "Open G (DGDGBD)",
        (38, 43, 50, 55, 59, 62),
    ),
}


def get_tuning(key: str) -> Tuning:
    try:
        return TUNINGS[key]
    except KeyError as exc:
        raise KeyError(
            f"Unknown tuning '{key}'. Available: {', '.join(TUNINGS)}"
        ) from exc
