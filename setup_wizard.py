"""Setup wizard: first-launch installation guide for Olga English Coach.

Shows a multi-step wizard:
1. Welcome (with internet check)
2. Install Ollama (auto-download with UAC support)
3. Choose and download AI model
4. Ready to start
"""

from __future__ import annotations

import logging
import os
import sys
import threading
import tkinter as tk
import urllib.request
from tkinter import ttk, messagebox
from pathlib import Path

logger = logging.getLogger("olga.wizard")

# Model choices: (name, display_name, size_gb, description)
MODEL_CHOICES = [
    ("qwen2.5:7b-instruct", "Qwen 2.5 7B (рекомендуется)", 4.7,
     "Лучший баланс скорости и качества. ~4.7 ГБ."),
    ("qwen2.5:3b-instruct", "Qwen 2.5 3B (быстрая)", 2.0,
     "Быстрая модель для слабых ПК. ~2 ГБ."),
    ("qwen2.5:14b-instruct", "Qwen 2.5 14B (умная)", 9.3,
     "Умная модель для мощных ПК. ~9.3 ГБ."),
    ("llama3.1:8b", "Llama 3.1 8B", 4.9,
     "Альтернативная модель от Meta. ~4.9 ГБ."),
    ("mistral", "Mistral 7B", 4.1,
     "Лёгкая модель от Mistral AI. ~4.1 ГБ."),
]


class SetupWizard:
    """Multi-step setup wizard shown on first launch."""

    def __init__(self, parent: tk.Tk, data_dir: Path, on_complete=None) -> None:
        self.parent = parent
        self.data_dir = data_dir
        self.on_complete = on_complete
        self.current_step = 0
        self.selected_model = "qwen2.5:7b-instruct"
        self._wizard_done = False

        # Check what's already done
        import ollama_installer as oi
        self._ollama_preinstalled = oi.is_ollama_installed() and oi.is_ollama_running()
        self._has_models = False
        if self._ollama_preinstalled:
            try:
                from ollama_client import OllamaClient
                client = OllamaClient()
                models = client.list_models()
                self._has_models = bool(models)
            except Exception:
                pass

        # Skip wizard if everything is ready
        if self._ollama_preinstalled and self._has_models:
            logger.info("Skipping wizard — Ollama and models already ready")
            if self.on_complete:
                self.on_complete()
            return

        self._build_wizard()

    def _build_wizard(self) -> None:
        from ui_theme import (
            BG, CARD_BG, TEXT_PRIMARY, TEXT_SECONDARY, TEXT_MUTED,
            ACCENT, BORDER, FONT_HEADING, FONT_BODY, FONT_SMALL,
            SUCCESS, make_button,
        )

        self.win = tk.Toplevel(self.parent)
        self.win.title("Установка Olga English Coach")
        self.win.geometry("560x480")
        self.win.resizable(False, False)
        self.win.transient(self.parent)
        self.win.grab_set()
        self.win.configure(bg=BG)
        self.win.protocol("WM_DELETE_WINDOW", self._on_close)

        # Header
        self.header_frame = tk.Frame(self.win, bg=BG)
        self.header_frame.pack(fill="x", padx=24, pady=(20, 8))

        self.title_label = tk.Label(self.header_frame, bg=BG, fg=TEXT_PRIMARY,
                                    font=FONT_HEADING)
        self.title_label.pack()

        self.subtitle_label = tk.Label(self.header_frame, bg=BG, fg=TEXT_SECONDARY,
                                       font=FONT_BODY, wraplength=500, justify="center")
        self.subtitle_label.pack(pady=(4, 0))

        # Progress bar
        self.progress_var = tk.IntVar(value=0)
        self.progress_bar = ttk.Progressbar(self.win, variable=self.progress_var,
                                            maximum=100, length=500)
        self.progress_bar.pack(pady=(8, 8))

        # Content area
        self.content_frame = tk.Frame(self.win, bg=BG)
        self.content_frame.pack(fill="both", expand=True, padx=24, pady=(0, 8))

        # Status label
        self.status_var = tk.StringVar(value="")
        self.status_label = tk.Label(self.win, textvariable=self.status_var,
                                     bg=BG, fg=TEXT_MUTED, font=FONT_SMALL,
                                     wraplength=500, justify="center")
        self.status_label.pack(pady=(0, 8))

        # Buttons
        self.btn_frame = tk.Frame(self.win, bg=BG)
        self.btn_frame.pack(fill="x", padx=24, pady=(0, 20))

        self.next_btn = make_button(self.btn_frame, "Далее →", self._next, accent=True)
        self.next_btn.pack(side="right")
        self.back_btn = make_button(self.btn_frame, "← Назад", self._prev)
        self.back_btn.pack(side="left", padx=(0, 8))
        self.skip_btn = make_button(self.btn_frame, "Пропустить", self._skip)
        self.skip_btn.pack(side="left")

        self._show_step()

    def _show_step(self) -> None:
        for child in self.content_frame.winfo_children():
            child.destroy()

        if self.current_step == 0:
            self._step_welcome()
        elif self.current_step == 1:
            self._step_install_ollama()
        elif self.current_step == 2:
            self._step_choose_model()
        elif self.current_step == 3:
            self._step_download_model()
        elif self.current_step == 4:
            self._step_done()

    def _step_welcome(self) -> None:
        from ui_theme import BG, TEXT_PRIMARY, TEXT_SECONDARY, FONT_BODY

        self.title_label.config(text="Добро пожаловать!")
        self.subtitle_label.config(
            text="Ольга — ваш AI-наставник для английского языка.\n"
                 "Работает полностью офлайн через локальную AI-модель Ollama.\n"
                 "Давайте настроим всё за 3 шага."
        )
        self.progress_var.set(0)
        self.back_btn.configure(state="disabled")
        self.next_btn.configure(state="disabled", text="Начать →")
        self.skip_btn.configure(state="normal")

        tk.Label(self.content_frame, bg=BG, fg=TEXT_SECONDARY, font=FONT_BODY,
                 text="Что будет установлено:\n\n"
                      "1. Ollama — локальный AI-движок (~250 МБ)\n"
                      "2. AI-модель — языковая модель (2–9 ГБ)\n"
                      "3. Проверка лицензии\n\n"
                      "Всё происходит автоматически. Нужен интернет.",
                 justify="left").pack(pady=(8, 0))

        # Internet check
        self._internet_status = tk.StringVar(value="Проверяю подключение к интернету...")
        tk.Label(self.content_frame, textvariable=self._internet_status,
                 bg=BG, fg=TEXT_SECONDARY, font=FONT_BODY).pack(pady=(8, 0))

        def _check_internet():
            try:
                urllib.request.urlopen("https://ollama.com", timeout=5)
                self._internet_ok = True
                self.win.after(0, lambda: self._internet_status.set("✅ Интернет подключён"))
                self.win.after(0, lambda: self.next_btn.configure(state="normal"))
            except Exception:
                self._internet_ok = False
                self.win.after(0, lambda: self._internet_status.set("❌ Нет интернета. Проверьте подключение."))
                self.win.after(0, lambda: self.next_btn.configure(state="normal"))

        self._internet_ok = False
        threading.Thread(target=_check_internet, daemon=True).start()

    def _step_install_ollama(self) -> None:
        from ui_theme import (BG, TEXT_PRIMARY, TEXT_SECONDARY, FONT_BODY,
                              SUCCESS, make_button)

        self.title_label.config(text="Шаг 1: Установка Ollama")
        self.subtitle_label.config(text="Локальный AI-движок для работы без интернета")
        self.progress_var.set(25)
        self.back_btn.configure(state="normal")
        self.next_btn.configure(state="disabled", text="Далее →")

        if self._ollama_preinstalled:
            tk.Label(self.content_frame, bg=BG, fg=SUCCESS, font=FONT_BODY,
                     text="✅ Ollama уже установлена и запущена!\n\n"
                          "Можно переходить к следующему шагу.").pack(pady=(20, 0))
            self.next_btn.configure(state="normal")
            return

        tk.Label(self.content_frame, bg=BG, fg=TEXT_SECONDARY, font=FONT_BODY,
                 text="Нажмите «Установить» для автоматической загрузки Ollama.\n"
                      "Размер: ~250 МБ. Это займёт 1–3 минуты.",
                 justify="center").pack(pady=(8, 12))

        self.ollama_progress = ttk.Progressbar(self.content_frame, length=400, mode="determinate")
        self.ollama_progress.pack(pady=(0, 8))

        def _install():
            install_btn.configure(state="disabled")
            self.status_var.set("Скачиваю Ollama...")

            def _pcb(stage, detail):
                if stage == "download":
                    self.status_var.set("Скачиваю Ollama...")
                elif stage == "download_progress":
                    try:
                        d, t = detail.split("/")
                        d, t = int(d), int(t)
                        if t > 0:
                            pct = int(d / t * 100)
                            self.ollama_progress["value"] = pct
                            self.status_var.set(f"Скачиваю... {pct}%")
                    except Exception:
                        pass
                elif stage == "install":
                    self.ollama_progress["value"] = 100
                    self.status_var.set("Устанавливаю...")
                elif stage == "launch":
                    self.status_var.set("Запускаю Ollama...")
                elif stage == "done":
                    self.status_var.set("✅ Ollama готова!")

            def _worker():
                import ollama_installer as oi
                ok, msg = oi.full_install(progress_callback=_pcb)
                if ok:
                    self._ollama_preinstalled = True
                    self.status_var.set("✅ Ollama установлена!")
                    self.win.after(500, lambda: self.next_btn.configure(state="normal"))
                else:
                    self.status_var.set(f"❌ {msg}")
                    self.win.after(1000, lambda: install_btn.configure(state="normal"))

            threading.Thread(target=_worker, daemon=True).start()

        install_btn = make_button(self.content_frame, "Установить Ollama", _install, accent=True)
        install_btn.pack(pady=(4, 0))

    def _step_choose_model(self) -> None:
        from ui_theme import (BG, CARD_BG, TEXT_PRIMARY, TEXT_SECONDARY, TEXT_MUTED,
                              ACCENT, BORDER, FONT_BODY, FONT_SMALL, make_button)

        self.title_label.config(text="Шаг 2: Выбор AI-модели")
        self.subtitle_label.config(text="Модель определяет качество и скорость ответов Ольги")
        self.progress_var.set(50)
        self.back_btn.configure(state="normal")
        self.next_btn.configure(state="normal", text="Загрузить →")

        tk.Label(self.content_frame, bg=BG, fg=TEXT_SECONDARY, font=FONT_BODY,
                 text="Выберите модель в зависимости от мощности вашего ПК:",
                 justify="left").pack(anchor="w", pady=(4, 8))

        self.model_var = tk.StringVar(value=self.selected_model)
        for model_id, display_name, size_gb, desc in MODEL_CHOICES:
            radio = tk.Radiobutton(self.content_frame, text=f"{display_name} — {size_gb} ГБ",
                                   variable=self.model_var, value=model_id,
                                   bg=BG, fg=TEXT_PRIMARY, selectcolor=BG,
                                   activebackground=BG, activeforeground=TEXT_PRIMARY,
                                   font=FONT_BODY, command=self._on_model_select)
            radio.pack(anchor="w", pady=(0, 2))
            tk.Label(self.content_frame, bg=BG, fg=TEXT_MUTED, font=FONT_SMALL,
                     text=f"    {desc}").pack(anchor="w", pady=(0, 6))

    def _on_model_select(self) -> None:
        self.selected_model = self.model_var.get()

    def _step_download_model(self) -> None:
        from ui_theme import BG, TEXT_SECONDARY, FONT_BODY, SUCCESS, make_button

        self.title_label.config(text="Шаг 3: Загрузка модели")
        self.subtitle_label.config(text=f"Модель: {self.selected_model}")
        self.progress_var.set(75)
        self.back_btn.configure(state="disabled")
        self.next_btn.configure(state="disabled", text="Готово →")

        self.model_progress = ttk.Progressbar(self.content_frame, length=400, mode="determinate")
        self.model_progress.pack(pady=(12, 8))

        model_log = tk.Text(self.content_frame, height=6, bg=BG, fg=TEXT_SECONDARY,
                            font=FONT_SMALL, relief="flat", wrap="word")
        model_log.pack(fill="x", pady=(0, 8))

        def _download():
            dl_btn.configure(state="disabled")

            def _progress(line):
                # Parse Ollama pull output: "pulling manifest...", "downloading: 45% ..."
                model_log.insert("end", line + "\n")
                model_log.see("end")
                if "%" in line:
                    try:
                        pct = int(line.split("%")[0].split()[-1])
                        self.model_progress["value"] = pct
                        self.status_var.set(f"Загрузка модели: {pct}%")
                    except Exception:
                        pass

            def _worker():
                import ollama_installer as oi
                ok, msg = oi.pull_model(self.selected_model, progress_callback=_progress)
                if ok:
                    self.model_progress["value"] = 100
                    self.status_var.set("✅ Модель загружена!")
                    model_log.insert("end", "\n✅ Модель успешно загружена!\n")
                    self.win.after(1000, lambda: self.next_btn.configure(state="normal"))
                else:
                    self.status_var.set(f"❌ {msg}")
                    self.win.after(1000, lambda: dl_btn.configure(state="normal"))

            threading.Thread(target=_worker, daemon=True).start()

        dl_btn = make_button(self.content_frame, "Загрузить модель", _download, accent=True)
        dl_btn.pack(pady=(4, 0))

        # Auto-start download
        self.win.after(500, _download)

    def _step_done(self) -> None:
        from ui_theme import BG, TEXT_PRIMARY, TEXT_SECONDARY, SUCCESS, FONT_BODY, FONT_HEADING

        self.title_label.config(text="Готово! 🎉")
        self.subtitle_label.config(text="Всё настроено. Ольга готова к работе!")
        self.progress_var.set(100)
        self.back_btn.configure(state="disabled")
        self.next_btn.configure(state="normal", text="Начать →")
        self.skip_btn.configure(state="disabled")

        tk.Label(self.content_frame, bg=BG, fg=SUCCESS, font=FONT_HEADING,
                 text="✅ Ollama установлена\n✅ Модель загружена\n✅ Ольга готова").pack(pady=(20, 0))

        tk.Label(self.content_frame, bg=BG, fg=TEXT_SECONDARY, font=FONT_BODY,
                 text="\nНапишите /start в чате, чтобы начать практику.\n"
                      "Ольга подберёт задание под ваш уровень.",
                 justify="center").pack(pady=(8, 0))

    def _next(self) -> None:
        if self.current_step == 4:
            self._finish()
            return
        self.current_step += 1
        self._show_step()

    def _prev(self) -> None:
        if self.current_step > 0:
            self.current_step -= 1
            self._show_step()

    def _skip(self) -> None:
        self._finish()

    def _finish(self) -> None:
        self._wizard_done = True
        try:
            self.win.destroy()
        except Exception:
            pass
        if self.on_complete:
            self.on_complete()

    def _on_close(self) -> None:
        self._finish()
