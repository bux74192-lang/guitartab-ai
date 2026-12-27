from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable

from .models import NoteEvent
from .tuning import Tuning, note_name


@dataclass(frozen=True)
class TabNote:
    string_index: int
    fret: int
    pitch: int
    start: float
    end: float
    velocity: float
    octave_shift: int = 0


@dataclass(frozen=True)
class TabEvent:
    start: float
    end: float
    notes: tuple[TabNote, ...]


@dataclass(frozen=True)
class AssignmentResult:
    events: tuple[TabEvent, ...]
    warnings: tuple[str, ...] = ()
    octave_shifted_notes: int = 0


def _candidate_positions(
    pitch: int, tuning: Tuning, max_fret: int
) -> list[tuple[int, int]]:
    candidates: list[tuple[int, int]] = []
    for string_index, open_pitch in enumerate(tuning.low_to_high):
        fret = pitch - open_pitch
        if 0 <= fret <= max_fret:
            candidates.append((string_index, fret))
    return candidates


def fit_pitch(
    pitch: int, tuning: Tuning, max_fret: int
) -> tuple[int, int, list[tuple[int, int]]]:
    """Fit a MIDI pitch to the guitar range, shifting by octaves if needed."""
    shifts = (0, 12, -12, 24, -24, 36, -36, 48, -48, 60, -60)
    for shift in shifts:
        adjusted = pitch + shift
        candidates = _candidate_positions(adjusted, tuning, max_fret)
        if candidates:
            return adjusted, shift, candidates
    raise ValueError(
        f"MIDI pitch {pitch} cannot be placed on {tuning.display_name} "
        f"within {max_fret} frets."
    )


def group_onsets(
    notes: Iterable[NoteEvent], tolerance_seconds: float = 0.05
) -> list[list[NoteEvent]]:
    """Group notes whose onset times are close enough to be one chord/strum."""
    ordered = sorted(notes, key=lambda note: (note.start, note.pitch))
    groups: list[list[NoteEvent]] = []
    current: list[NoteEvent] = []
    group_start: float | None = None

    for note in ordered:
        if group_start is None or note.start - group_start <= tolerance_seconds:
            current.append(note)
            if group_start is None or note.start < group_start:
                group_start = note.start
        else:
            groups.append(current)
            current = [note]
            group_start = note.start

    if current:
        groups.append(current)
    return groups


def _score_assignment(
    chosen: tuple[tuple[int, int, int, float, float, float, int], ...],
    previous_position: int,
    previous_strings: tuple[int, ...] = (),
) -> tuple[float, int]:
    string_indices = [item[0] for item in chosen]
    frets = [item[1] for item in chosen]
    fretted_frets = [fret for fret in frets if fret > 0]
    hand_position = min(fretted_frets) if fretted_frets else 0

    fret_span = max(frets) - min(frets)
    string_span = max(string_indices) - min(string_indices)
    open_string_count = sum(fret == 0 for fret in frets)

    # Large position shifts are real, but should not outweigh an impossible
    # high-fret chord voicing. Cap the movement term and also charge for the
    # absolute fret height so open/low-position shapes remain competitive.
    movement_distance = min(abs(hand_position - previous_position), 6)
    if previous_strings:
        string_jump = min(
            abs(current_string - previous_string)
            for current_string in string_indices
            for previous_string in previous_strings
        )
    else:
        string_jump = 0

    cost = (
        movement_distance * 0.55
        + string_jump * 0.70
        + fret_span * 1.45
        + string_span * 0.20
        + sum(frets) * 0.07
        - open_string_count * 0.80
    )
    return cost, hand_position


def _assign_group(
    group: list[NoteEvent],
    tuning: Tuning,
    max_fret: int,
    previous_position: int,
    previous_strings: tuple[int, ...] = (),
) -> tuple[list[tuple[float, int, tuple]], list[str], int]:
    fitted: list[
        tuple[NoteEvent, int, int, list[tuple[int, int]]]
    ] = []
    warnings: list[str] = []
    octave_shifts = 0

    for note in group:
        adjusted, shift, candidates = fit_pitch(note.pitch, tuning, max_fret)
        if shift != 0:
            octave_shifts += 1
        fitted.append((note, adjusted, shift, candidates))

    string_count = len(tuning.low_to_high)
    if len(fitted) > string_count:
        warnings.append(
            f"Detected {len(fitted)} simultaneous notes, but the guitar has "
            f"{string_count} strings. The {string_count} loudest notes were kept."
        )
        fitted.sort(key=lambda item: item[0].velocity, reverse=True)
        fitted = fitted[:string_count]

    options: list[tuple[float, int, tuple]] = []

    def recurse(
        index: int,
        used_strings: set[int],
        chosen: list[tuple[int, int, int, float, float, float, int]],
    ) -> None:
        if index == len(fitted):
            cost, position = _score_assignment(
                tuple(chosen), previous_position, previous_strings
            )
            options.append((cost, position, tuple(chosen)))
            return

        note, adjusted_pitch, shift, candidates = fitted[index]
        for string_index, fret in candidates:
            if string_index in used_strings:
                continue
            used_strings.add(string_index)
            chosen.append(
                (
                    string_index,
                    fret,
                    adjusted_pitch,
                    note.start,
                    note.end,
                    note.velocity,
                    shift,
                )
            )
            recurse(index + 1, used_strings, chosen)
            chosen.pop()
            used_strings.remove(string_index)

    recurse(0, set(), [])
    options.sort(key=lambda item: item[0])
    return options[:30], warnings, octave_shifts


def assign_notes(
    notes: Iterable[NoteEvent],
    tuning: Tuning,
    *,
    max_fret: int = 24,
    onset_tolerance_seconds: float = 0.05,
    beam_width: int = 80,
) -> AssignmentResult:
    """Assign detected MIDI notes to strings and frets using beam search.

    The search prefers playable chords, small fret/string spans, open strings
    and smooth movement of the fretting hand. It is a heuristic, not a perfect
    guitar fingering model.
    """
    if max_fret < 1:
        raise ValueError("max_fret must be at least 1")

    groups = group_onsets(notes, onset_tolerance_seconds)
    if not groups:
        return AssignmentResult(events=(), warnings=(), octave_shifted_notes=0)

    @dataclass(frozen=True)
    class BeamState:
        events: tuple[TabEvent, ...]
        cost: float
        position: int
        last_strings: tuple[int, ...] = ()

    states = [BeamState(events=(), cost=0.0, position=0)]
    all_warnings: list[str] = []
    octave_shifted = 0

    for group in groups:
        next_states: dict[tuple, BeamState] = {}
        group_warnings: list[str] = []
        group_octave_shifts = 0

        for state in states:
            options, warnings, octave_shifts = _assign_group(
                group,
                tuning,
                max_fret,
                state.position,
                state.last_strings,
            )
            if not group_warnings:
                group_warnings = warnings
            group_octave_shifts += octave_shifts

            for local_cost, position, chosen in options:
                tab_notes = tuple(
                    TabNote(
                        string_index=string_index,
                        fret=fret,
                        pitch=pitch,
                        start=start,
                        end=end,
                        velocity=velocity,
                        octave_shift=shift,
                    )
                    for string_index, fret, pitch, start, end, velocity, shift in chosen
                )
                event = TabEvent(
                    start=min(note.start for note in group),
                    end=max(note.end for note in group),
                    notes=tab_notes,
                )
                current_key = tuple(
                    (item.string_index, item.fret, item.pitch)
                    for item in tab_notes
                )
                total_cost = state.cost + local_cost
                candidate = BeamState(
                    events=state.events + (event,),
                    cost=total_cost,
                    position=position,
                    last_strings=tuple(
                        sorted(note.string_index for note in tab_notes)
                    ),
                )
                existing = next_states.get(current_key)
                if existing is None or total_cost < existing.cost:
                    next_states[current_key] = candidate

        if not next_states:
            raise RuntimeError("Failed to assign notes to guitar strings.")

        all_warnings.extend(group_warnings)
        octave_shifted += group_octave_shifts
        states = sorted(next_states.values(), key=lambda item: item.cost)[
            :beam_width
        ]

    best = min(states, key=lambda item: item.cost)
    return AssignmentResult(
        events=best.events,
        warnings=tuple(dict.fromkeys(all_warnings)),
        octave_shifted_notes=octave_shifted,
    )


def render_ascii_tab(
    events: Iterable[TabEvent],
    tuning: Tuning,
    *,
    bars_every_events: int = 8,
) -> str:
    """Render events as an ASCII tablature."""
    event_list = list(events)
    if not event_list:
        return ""

    max_fret = max(note.fret for event in event_list for note in event.notes)
    cell_width = max(3, len(str(max_fret)) + 2)
    string_count = len(tuning.low_to_high)
    lines: list[str] = []

    for display_index, label in enumerate(tuning.labels_high_to_low):
        string_index = string_count - 1 - display_index
        parts = [f"{label}|"]

        for event_index, event in enumerate(event_list):
            fret_by_string = {
                note.string_index: note.fret for note in event.notes
            }
            token = str(fret_by_string.get(string_index, "-"))
            cell = token.center(cell_width, "-")

            if event_index == 0:
                parts.append(cell)
            elif event_index % bars_every_events == 0:
                parts.append("||" + cell)
            else:
                parts.append("|" + cell)

        parts.append("|")
        lines.append("".join(parts))

    return "\n".join(lines)


def events_to_dict(
    events: Iterable[TabEvent],
    *,
    tuning: Tuning,
    source: str | None = None,
    generated_at: str | None = None,
) -> dict:
    return {
        "format": "guitartab-ai-tab-json",
        "version": 1,
        "source": source,
        "generated_at": generated_at,
        "tuning": {
            "key": tuning.key,
            "name": tuning.display_name,
            "low_to_high_midi": list(tuning.low_to_high),
            "labels_high_to_low": list(tuning.labels_high_to_low),
        },
        "events": [
            {
                "start": round(event.start, 4),
                "end": round(event.end, 4),
                "notes": [
                    {
                        "string_index": note.string_index,
                        "string_label": tuning.labels_high_to_low[
                            len(tuning.low_to_high) - 1 - note.string_index
                        ],
                        "fret": note.fret,
                        "midi": note.pitch,
                        "note": note_name(note.pitch),
                        "velocity": round(note.velocity, 4),
                        "octave_shift": note.octave_shift,
                    }
                    for note in sorted(
                        event.notes, key=lambda item: item.string_index
                    )
                ],
            }
            for event in events
        ],
    }
