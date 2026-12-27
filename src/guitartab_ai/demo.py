from __future__ import annotations

from .models import NoteEvent


def demo_notes() -> tuple[NoteEvent, ...]:
    """A short first-position melody and C major chord used by ``--demo``."""
    melody = [
        (0.00, 0.42, 64, 0.85),  # E4
        (0.42, 0.84, 65, 0.85),  # F4
        (0.84, 1.26, 67, 0.90),  # G4
        (1.26, 1.68, 64, 0.82),  # E4
        (1.68, 2.10, 62, 0.82),  # D4
        (2.10, 2.52, 60, 0.82),  # C4
    ]
    chord = [
        (2.62, 3.55, 48, 0.78),  # C3
        (2.62, 3.55, 55, 0.76),  # G3
        (2.62, 3.55, 60, 0.76),  # C4
        (2.62, 3.55, 64, 0.78),  # E4
    ]
    return tuple(
        NoteEvent(start=start, end=end, pitch=pitch, velocity=velocity)
        for start, end, pitch, velocity in melody + chord
    )
