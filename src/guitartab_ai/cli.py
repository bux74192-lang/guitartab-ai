from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Sequence

from . import __version__
from .demo import demo_notes
from .i18n import SUPPORTED_LANGUAGES, Translator, detect_language_from_argv
from .pipeline import process_input
from .transcription import DependencyMissingError, TranscriptionError
from .tuning import TUNINGS


def build_parser(tr: Translator) -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="guitartab-ai",
        description=tr.t("cli.description"),
    )
    parser.add_argument(
        "input",
        nargs="?",
        help=tr.t("cli.input_help"),
    )
    parser.add_argument(
        "-o",
        "--output-dir",
        default="output",
        help=tr.t("cli.output_dir_help"),
    )
    parser.add_argument(
        "-l",
        "--lang",
        choices=sorted(SUPPORTED_LANGUAGES),
        default=None,
        help=tr.t("cli.lang_help"),
    )
    parser.add_argument(
        "--tuning",
        choices=sorted(TUNINGS),
        default="standard",
        help=tr.t("cli.tuning_help"),
    )
    parser.add_argument(
        "--max-fret",
        type=int,
        default=24,
        help=tr.t("cli.max_fret_help"),
    )
    parser.add_argument(
        "--onset-threshold",
        type=float,
        default=0.5,
        help=tr.t("cli.onset_help"),
    )
    parser.add_argument(
        "--frame-threshold",
        type=float,
        default=0.3,
        help=tr.t("cli.frame_help"),
    )
    parser.add_argument(
        "--min-note-length-ms",
        type=float,
        default=127.7,
        help=tr.t("cli.min_note_help"),
    )
    parser.add_argument(
        "--track",
        type=int,
        default=None,
        help=tr.t("cli.track_help"),
    )
    parser.add_argument(
        "--format",
        choices=("txt", "json", "all"),
        default="all",
        help=tr.t("cli.format_help"),
    )
    parser.add_argument(
        "--save-midi",
        action=argparse.BooleanOptionalAction,
        default=True,
        help=tr.t("cli.save_midi_help"),
    )
    parser.add_argument(
        "--demo",
        action="store_true",
        help=tr.t("cli.demo_help"),
    )
    parser.add_argument(
        "--gui",
        action="store_true",
        help=tr.t("cli.gui_help"),
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"guitartab-ai {__version__}",
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    raw_argv = list(sys.argv[1:] if argv is None else argv)
    language = detect_language_from_argv(raw_argv)
    tr = Translator(language)
    parser = build_parser(tr)
    args = parser.parse_args(raw_argv)

    if args.gui:
        from .gui import launch_gui

        launch_gui(language=args.lang or language)
        return 0

    if not args.demo and not args.input:
        parser.error(tr.t("error.input_required"))

    try:
        result = process_input(
            args.input,
            args.output_dir,
            translator=tr,
            tuning_key=args.tuning,
            max_fret=args.max_fret,
            onset_threshold=args.onset_threshold,
            frame_threshold=args.frame_threshold,
            minimum_note_length_ms=args.min_note_length_ms,
            track_index=args.track,
            output_format=args.format,
            save_midi=args.save_midi,
            demo_notes=demo_notes() if args.demo else None,
        )
    except DependencyMissingError as exc:
        print(f"{tr.t('error.dependency_missing')}\n{exc}", file=sys.stderr)
        return 2
    except (
        FileNotFoundError,
        ValueError,
        KeyError,
        IndexError,
        TranscriptionError,
        OSError,
    ) as exc:
        print(tr.t("error.process_failed", error=exc), file=sys.stderr)
        return 1

    if result.tab_path:
        print(f"\n{result.tab_path.read_text(encoding='utf-8')}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
