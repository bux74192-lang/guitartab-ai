from __future__ import annotations

import os
import subprocess
import sys
import threading
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, scrolledtext, ttk

from .demo import demo_notes
from .i18n import SUPPORTED_LANGUAGES, Translator
from .pipeline import process_input
from .tuning import TUNINGS


class GuitarTabApp:
    def __init__(self, root: tk.Tk, language: str = "en") -> None:
        self.root = root
        self.tr = Translator(language)
        self.output_dir = tk.StringVar(value="output")
        self.input_path = tk.StringVar()
        self.language_var = tk.StringVar(
            value=SUPPORTED_LANGUAGES[self.tr.language]
        )
        self.tuning_var = tk.StringVar(value="standard")
        self.format_var = tk.StringVar(value="all")
        self.status_var = tk.StringVar()
        self.widgets: dict[str, tk.Widget] = {}

        self._build_ui()
        self._retranslate()

    def _build_ui(self) -> None:
        self.root.geometry("980x720")
        self.root.minsize(760, 560)

        main = ttk.Frame(self.root, padding=14)
        main.pack(fill=tk.BOTH, expand=True)

        title = ttk.Label(main, font=("Segoe UI", 18, "bold"))
        title.grid(row=0, column=0, columnspan=3, sticky=tk.W, pady=(0, 10))
        self.widgets["title"] = title

        self._add_label(main, "language", 1, 0)
        language_combo = ttk.Combobox(
            main,
            textvariable=self.language_var,
            values=list(SUPPORTED_LANGUAGES.values()),
            state="readonly",
            width=18,
        )
        language_combo.grid(row=1, column=1, sticky=tk.W, padx=(0, 18), pady=4)
        language_combo.bind("<<ComboboxSelected>>", self._on_language_change)
        self.widgets["language_combo"] = language_combo

        self._add_label(main, "tuning", 1, 2)
        tuning_combo = ttk.Combobox(
            main,
            textvariable=self.tuning_var,
            values=list(TUNINGS),
            state="readonly",
            width=24,
        )
        tuning_combo.grid(row=1, column=3, sticky=tk.W, pady=4)
        self.widgets["tuning_combo"] = tuning_combo

        self._add_label(main, "input_file", 2, 0)
        input_entry = ttk.Entry(main, textvariable=self.input_path)
        input_entry.grid(row=2, column=1, columnspan=2, sticky=tk.EW, pady=4)
        input_button = ttk.Button(main, command=self._choose_input)
        input_button.grid(row=2, column=3, sticky=tk.EW, padx=(8, 0), pady=4)
        self.widgets["input_button"] = input_button

        self._add_label(main, "output_dir", 3, 0)
        output_entry = ttk.Entry(main, textvariable=self.output_dir)
        output_entry.grid(row=3, column=1, columnspan=2, sticky=tk.EW, pady=4)
        output_button = ttk.Button(main, command=self._choose_output_dir)
        output_button.grid(row=3, column=3, sticky=tk.EW, padx=(8, 0), pady=4)
        self.widgets["output_button"] = output_button

        self._add_label(main, "format", 4, 0)
        format_combo = ttk.Combobox(
            main,
            textvariable=self.format_var,
            values=("all", "txt", "json"),
            state="readonly",
            width=12,
        )
        format_combo.grid(row=4, column=1, sticky=tk.W, pady=4)
        self.widgets["format_combo"] = format_combo

        actions = ttk.Frame(main)
        actions.grid(row=5, column=0, columnspan=4, sticky=tk.EW, pady=(12, 8))
        generate_button = ttk.Button(actions, command=self._run)
        generate_button.pack(side=tk.LEFT)
        self.widgets["generate_button"] = generate_button

        demo_button = ttk.Button(actions, command=self._run_demo)
        demo_button.pack(side=tk.LEFT, padx=8)
        self.widgets["demo_button"] = demo_button

        open_button = ttk.Button(actions, command=self._open_output_folder)
        open_button.pack(side=tk.LEFT)
        self.widgets["open_button"] = open_button

        status = ttk.Label(main, textvariable=self.status_var, foreground="#555")
        status.grid(row=6, column=0, columnspan=4, sticky=tk.W, pady=(0, 8))
        self.widgets["status"] = status

        preview_label = ttk.Label(main)
        preview_label.grid(row=7, column=0, columnspan=4, sticky=tk.W)
        self.widgets["preview_label"] = preview_label

        self.preview = scrolledtext.ScrolledText(
            main,
            wrap=tk.NONE,
            font=("Consolas", 10),
            height=24,
        )
        self.preview.grid(row=8, column=0, columnspan=4, sticky=tk.NSEW, pady=(6, 0))

        main.columnconfigure(1, weight=1)
        main.columnconfigure(2, weight=1)
        main.rowconfigure(8, weight=1)

    def _add_label(self, parent: ttk.Frame, key: str, row: int, column: int) -> None:
        label = ttk.Label(parent)
        label.grid(row=row, column=column, sticky=tk.W, padx=(0, 8), pady=4)
        self.widgets[f"label_{key}"] = label

    def _retranslate(self) -> None:
        self.root.title(self.tr.t("gui.title"))
        self.widgets["title"].configure(text=self.tr.t("app_name"))
        for key in ("language", "tuning", "input_file", "output_dir", "format"):
            self.widgets[f"label_{key}"].configure(text=self.tr.t(f"gui.{key}"))
        self.widgets["input_button"].configure(text=self.tr.t("gui.browse"))
        self.widgets["output_button"].configure(text=self.tr.t("gui.browse"))
        self.widgets["generate_button"].configure(text=self.tr.t("gui.generate"))
        self.widgets["demo_button"].configure(text=self.tr.t("gui.demo"))
        self.widgets["open_button"].configure(text=self.tr.t("gui.open_output"))
        self.widgets["preview_label"].configure(text=self.tr.t("gui.preview"))
        if self.status_var.get() in {"", self.tr.t("gui.ready")}:
            self.status_var.set(self.tr.t("gui.ready"))

    def _on_language_change(self, _event: object = None) -> None:
        selected = self.language_var.get()
        code = "en"
        for language_code, display_name in SUPPORTED_LANGUAGES.items():
            if selected in {language_code, display_name}:
                code = language_code
                break
        self.tr = Translator(code)
        self.language_var.set(SUPPORTED_LANGUAGES[code])
        self._retranslate()

    def _choose_input(self) -> None:
        path = filedialog.askopenfilename(
            title=self.tr.t("gui.input_file_title"),
            filetypes=[
                (
                    self.tr.t("gui.file_types"),
                    "*.wav *.mp3 *.m4a *.flac *.ogg *.mid *.midi",
                ),
                ("MIDI", "*.mid *.midi"),
                ("Audio", "*.wav *.mp3 *.m4a *.flac *.ogg"),
                (self.tr.t("gui.all_files"), "*.*"),
            ],
        )
        if path:
            self.input_path.set(path)

    def _choose_output_dir(self) -> None:
        path = filedialog.askdirectory(title=self.tr.t("gui.output_dir_title"))
        if path:
            self.output_dir.set(path)

    def _set_running(self, running: bool) -> None:
        state = tk.DISABLED if running else tk.NORMAL
        for key in ("generate_button", "demo_button", "input_button", "output_button"):
            self.widgets[key].configure(state=state)

    def _run(self) -> None:
        if not self.input_path.get().strip():
            messagebox.showwarning(
                self.tr.t("gui.title"), self.tr.t("error.input_required")
            )
            return
        self._start_worker(self.input_path.get(), demo=False)

    def _run_demo(self) -> None:
        self._start_worker(None, demo=True)

    def _start_worker(self, input_path: str | None, *, demo: bool) -> None:
        self._set_running(True)
        self.status_var.set(self.tr.t("gui.running"))
        self.preview.delete("1.0", tk.END)

        def worker() -> None:
            try:
                result = process_input(
                    input_path,
                    self.output_dir.get(),
                    translator=self.tr,
                    tuning_key=self.tuning_var.get(),
                    output_format=self.format_var.get(),
                    demo_notes=demo_notes() if demo else None,
                    logger=lambda message: self.root.after(
                        0, self.status_var.set, message
                    ),
                )
                self.root.after(0, self._on_success, result.tab_text)
            except Exception as exc:  # noqa: BLE001 - GUI must show all errors.
                self.root.after(0, self._on_error, exc)

        threading.Thread(target=worker, daemon=True).start()

    def _on_success(self, tab_text: str) -> None:
        self.preview.insert("1.0", tab_text)
        self.status_var.set(self.tr.t("gui.done"))
        self._set_running(False)

    def _on_error(self, exc: Exception) -> None:
        self.status_var.set(self.tr.t("gui.error"))
        messagebox.showerror(self.tr.t("gui.title"), str(exc))
        self._set_running(False)

    def _open_output_folder(self) -> None:
        path = Path(self.output_dir.get())
        path.mkdir(parents=True, exist_ok=True)
        try:
            if sys.platform.startswith("win"):
                os.startfile(path)  # type: ignore[attr-defined]
            elif sys.platform == "darwin":
                subprocess.Popen(["open", str(path)])
            else:
                subprocess.Popen(["xdg-open", str(path)])
        except OSError as exc:
            messagebox.showerror(self.tr.t("gui.title"), str(exc))


def launch_gui(language: str = "en") -> None:
    root = tk.Tk()
    GuitarTabApp(root, language=language)
    root.mainloop()
