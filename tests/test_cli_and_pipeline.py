from pathlib import Path

import pretty_midi

from guitartab_ai.cli import main
from guitartab_ai.i18n import Translator
from guitartab_ai.pipeline import process_input


def test_demo_cli_writes_txt_and_json(tmp_path: Path, capsys):
    exit_code = main(
        [
            "--demo",
            "--output-dir",
            str(tmp_path),
            "--lang",
            "en",
            "--format",
            "all",
        ]
    )
    captured = capsys.readouterr()

    assert exit_code == 0
    assert (tmp_path / "demo.tab.txt").is_file()
    assert (tmp_path / "demo.tab.json").is_file()
    assert "E4|" in captured.out


def test_pipeline_reads_midi(tmp_path: Path):
    midi_path = tmp_path / "sample.mid"
    midi = pretty_midi.PrettyMIDI()
    instrument = pretty_midi.Instrument(program=25)
    instrument.notes.append(
        pretty_midi.Note(velocity=100, pitch=64, start=0.0, end=0.5)
    )
    instrument.notes.append(
        pretty_midi.Note(velocity=100, pitch=67, start=0.5, end=1.0)
    )
    midi.instruments.append(instrument)
    midi.write(str(midi_path))

    result = process_input(
        midi_path,
        tmp_path / "out",
        translator=Translator("en"),
        output_format="txt",
    )

    assert result.event_count == 2
    assert result.tab_path is not None
    assert result.tab_path.read_text(encoding="utf-8").startswith("# GuitarTab AI")
