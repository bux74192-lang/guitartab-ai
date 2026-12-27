from guitartab_ai.models import NoteEvent
from guitartab_ai.tabs import (
    assign_notes,
    events_to_dict,
    fit_pitch,
    render_ascii_tab,
)
from guitartab_ai.tuning import TUNINGS, get_tuning


def test_fit_open_strings():
    tuning = get_tuning("standard")
    assert fit_pitch(40, tuning, 24)[1] == 0
    assert fit_pitch(64, tuning, 24)[1] == 0
    assert fit_pitch(40, tuning, 24)[2] == [(0, 0)]
    assert (5, 0) in fit_pitch(64, tuning, 24)[2]


def test_low_note_is_shifted_up_an_octave():
    tuning = get_tuning("standard")
    adjusted, shift, candidates = fit_pitch(28, tuning, 24)  # E1
    assert adjusted == 40
    assert shift == 12
    assert candidates == [(0, 0)]


def test_chord_uses_distinct_strings():
    tuning = get_tuning("standard")
    notes = [
        NoteEvent(0.0, 1.0, 48, 0.8),  # C3
        NoteEvent(0.0, 1.0, 55, 0.8),  # G3
        NoteEvent(0.0, 1.0, 60, 0.8),  # C4
        NoteEvent(0.0, 1.0, 64, 0.8),  # E4
    ]
    result = assign_notes(notes, tuning)
    assert len(result.events) == 1
    event = result.events[0]
    assert len(event.notes) == 4
    assert len({note.string_index for note in event.notes}) == 4
    assert all(0 <= note.fret <= 24 for note in event.notes)


def test_melody_stays_on_high_e_string_when_playable():
    tuning = get_tuning("standard")
    notes = [
        NoteEvent(0.0, 0.3, 64),  # E4
        NoteEvent(0.3, 0.6, 65),  # F4
        NoteEvent(0.6, 0.9, 67),  # G4
    ]
    result = assign_notes(notes, tuning)
    assert len(result.events) == 3
    assert all(event.notes[0].string_index == 5 for event in result.events)
    assert [event.notes[0].fret for event in result.events] == [0, 1, 3]


def test_ascii_tab_lines_are_aligned():
    tuning = get_tuning("standard")
    notes = [
        NoteEvent(0.0, 0.4, 64),
        NoteEvent(0.4, 0.8, 67),
        NoteEvent(0.8, 1.2, 72),
        NoteEvent(1.2, 1.6, 40),
    ]
    result = assign_notes(notes, tuning)
    text = render_ascii_tab(result.events, tuning)
    lines = text.splitlines()
    assert len(lines) == 6
    assert all(line.startswith(("E", "B", "G", "D", "A")) for line in lines)
    assert len({len(line) for line in lines}) == 1
    assert "|" in lines[0]


def test_json_export_is_serializable():
    tuning = get_tuning("standard")
    notes = [NoteEvent(0.0, 0.5, 64)]
    result = assign_notes(notes, tuning)
    payload = events_to_dict(result.events, tuning=tuning, source="test")
    assert payload["events"][0]["notes"][0]["note"] == "E4"
    assert payload["tuning"]["key"] == "standard"


def test_all_presets_have_six_strings():
    for tuning in TUNINGS.values():
        assert len(tuning.low_to_high) == 6
        assert tuning.low_to_high == tuple(sorted(tuning.low_to_high))
