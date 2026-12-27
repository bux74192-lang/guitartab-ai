import sys
import types
from pathlib import Path

from guitartab_ai.transcription import transcribe_audio


class FakeMidiData:
    def write(self, path: str) -> None:
        Path(path).write_bytes(b"MThdfake")


def fake_predict(audio_path: str, **kwargs):
    note_events = [(0.0, 0.5, 64, 0.8, None)]
    return {}, FakeMidiData(), note_events


def test_transcribe_audio_converts_basic_pitch_events(tmp_path: Path, monkeypatch):
    fake_package = types.ModuleType("basic_pitch")
    fake_package.ICASSP_2022_MODEL_PATH = "fake-model-path"
    fake_inference = types.ModuleType("basic_pitch.inference")
    fake_inference.predict = fake_predict

    monkeypatch.setitem(sys.modules, "basic_pitch", fake_package)
    monkeypatch.setitem(sys.modules, "basic_pitch.inference", fake_inference)

    audio = tmp_path / "sample.wav"
    audio.write_bytes(b"fake audio")
    output_dir = tmp_path / "out"

    result = transcribe_audio(audio, output_dir)

    assert result.notes[0].pitch == 64
    assert result.notes[0].start == 0.0
    assert result.midi_path == output_dir / "sample.mid"
    assert result.midi_path.read_bytes() == b"MThdfake"
