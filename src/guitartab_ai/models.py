from __future__ import annotations

from dataclasses import asdict, dataclass


@dataclass(frozen=True)
class NoteEvent:
    """A single detected or imported note.

    Times are in seconds. ``pitch`` is a MIDI note number (60 = C4).
    """

    start: float
    end: float
    pitch: int
    velocity: float = 1.0

    def __post_init__(self) -> None:
        if self.start < 0:
            raise ValueError("start time must be non-negative")
        if self.end < self.start:
            raise ValueError("end time must be greater than or equal to start time")
        if not 0 <= int(self.pitch) <= 127:
            raise ValueError("MIDI pitch must be between 0 and 127")

    def to_dict(self) -> dict[str, float | int]:
        return asdict(self)
