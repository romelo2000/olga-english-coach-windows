"""Ollama installer: auto-detect, download, install, and launch Ollama.

Cross-platform: supports macOS and Windows.
- macOS: downloads Ollama-darwin.zip, extracts to /Applications
- Windows: downloads OllamaSetup.exe, runs silent install to %LOCALAPPDATA%
"""

from __future__ import annotations

import hashlib
import os
import shutil
import subprocess
import sys
import threading
import time
import urllib.request
import urllib.error
import logging
from pathlib import Path

_logger = logging.getLogger("olga.installer")

IS_WINDOWS = sys.platform == "win32"
IS_MACOS = sys.platform == "darwin"

if IS_WINDOWS:
    OLLAMA_DOWNLOAD_URL = "https://ollama.com/download/OllamaSetup.exe"
    OLLAMA_APP_PATH = Path(os.environ.get("LOCALAPPDATA", str(Path.home() / "AppData" / "Local"))) / "Programs" / "Ollama"
    OLLAMA_BIN_PATH = OLLAMA_APP_PATH / "ollama.exe"
    TMP_DIR = Path(os.environ.get("TEMP", str(Path.home() / "AppData" / "Local" / "Temp")))
else:
    OLLAMA_DOWNLOAD_URL = "https://ollama.com/download/Ollama-darwin.zip"
    OLLAMA_APP_PATH = Path("/Applications/Ollama.app")
    OLLAMA_BIN_PATH = OLLAMA_APP_PATH / "Contents" / "MacOS" / "Ollama"
    TMP_DIR = Path("/tmp")

INSTALL_LOCK = threading.Lock()


def is_ollama_installed() -> bool:
    """Check if Ollama binary is available."""
    found = shutil.which("ollama")
    if found:
        return True
    if IS_WINDOWS:
        paths = [
            str(OLLAMA_BIN_PATH),
            str(Path(os.environ.get("PROGRAMFILES", "C:\\Program Files")) / "Ollama" / "ollama.exe"),
            str(Path(os.environ.get("LOCALAPPDATA", "")) / "Programs" / "Ollama" / "ollama.exe"),
        ]
    else:
        paths = [
            str(OLLAMA_APP_PATH / "Contents" / "MacOS" / "Ollama"),
            str(Path.home() / ".ollama" / "bin" / "ollama"),
            "/opt/homebrew/bin/ollama",
            "/usr/local/bin/ollama",
        ]
    for path in paths:
        if os.path.isfile(path) and os.access(path, os.X_OK):
            return True
    return False


def is_ollama_running() -> bool:
    """Check if Ollama server is responding on localhost:11434."""
    try:
        req = urllib.request.Request("http://127.0.0.1:11434/api/tags", method="GET")
        with urllib.request.urlopen(req, timeout=2) as resp:
            return resp.status == 200
    except Exception:
        return False


def get_ollama_binary() -> str | None:
    """Return path to ollama binary, or None if not found."""
    found = shutil.which("ollama")
    if found:
        return found
    if IS_WINDOWS:
        paths = [
            str(OLLAMA_BIN_PATH),
            str(Path(os.environ.get("PROGRAMFILES", "C:\\Program Files")) / "Ollama" / "ollama.exe"),
            str(Path(os.environ.get("LOCALAPPDATA", "")) / "Programs" / "Ollama" / "ollama.exe"),
        ]
    else:
        paths = [
            str(OLLAMA_APP_PATH / "Contents" / "MacOS" / "Ollama"),
            str(Path.home() / ".ollama" / "bin" / "ollama"),
            "/opt/homebrew/bin/ollama",
            "/usr/local/bin/ollama",
        ]
    for path in paths:
        if os.path.isfile(path) and os.access(path, os.X_OK):
            return path
    return None


def download_ollama(progress_callback=None) -> tuple[bool, str]:
    """Download and install Ollama. Cross-platform.
    progress_callback(downloaded_bytes, total_bytes) is called periodically.
    Returns (success, message).
    """
    with INSTALL_LOCK:
        if IS_WINDOWS:
            return _download_windows(progress_callback)
        else:
            return _download_macos(progress_callback)


def _download_macos(progress_callback=None) -> tuple[bool, str]:
    """Download Ollama-darwin.zip and install to /Applications."""
    if OLLAMA_APP_PATH.exists():
        return True, "Ollama уже установлена."

    tmp_zip = TMP_DIR / "Ollama-darwin.zip"
    try:
        req = urllib.request.Request(OLLAMA_DOWNLOAD_URL, method="GET")
        req.add_header("User-Agent", "OlgaEnglishCoach/1.0")
        with urllib.request.urlopen(req, timeout=30) as resp:
            total = int(resp.headers.get("Content-Length", 0))
            downloaded = 0
            with open(tmp_zip, "wb") as f:
                while True:
                    chunk = resp.read(65536)
                    if not chunk:
                        break
                    f.write(chunk)
                    downloaded += len(chunk)
                    if progress_callback:
                        progress_callback(downloaded, total)
    except Exception as exc:
        return False, f"Не удалось скачать Ollama: {exc}"

    try:
        result = subprocess.run(
            ["unzip", "-o", str(tmp_zip), "-d", "/Applications/"],
            capture_output=True, text=True, timeout=60,
        )
        tmp_zip.unlink(missing_ok=True)
        if result.returncode != 0:
            return False, f"Не удалось распаковать: {result.stderr.strip()}"
    except Exception as exc:
        tmp_zip.unlink(missing_ok=True)
        return False, f"Ошибка при распаковке: {exc}"

    if not OLLAMA_APP_PATH.exists():
        return False, "Ollama.app не найден после распаковки."

    try:
        subprocess.run(["xattr", "-cr", str(OLLAMA_APP_PATH)], capture_output=True, timeout=10)
    except Exception:
        pass

    return True, "Ollama успешно установлена."


def _download_windows(progress_callback=None) -> tuple[bool, str]:
    """Download OllamaSetup.exe and run silent install.
    Tries normal install first, then UAC-elevated install if needed."""
    if OLLAMA_BIN_PATH.exists():
        return True, "Ollama уже установлена."

    tmp_exe = TMP_DIR / "OllamaSetup.exe"
    try:
        req = urllib.request.Request(OLLAMA_DOWNLOAD_URL, method="GET")
        req.add_header("User-Agent", "OlgaEnglishCoach/1.0")
        with urllib.request.urlopen(req, timeout=30) as resp:
            total = int(resp.headers.get("Content-Length", 0))
            downloaded = 0
            with open(tmp_exe, "wb") as f:
                while True:
                    chunk = resp.read(65536)
                    if not chunk:
                        break
                    f.write(chunk)
                    downloaded += len(chunk)
                    if progress_callback:
                        progress_callback(downloaded, total)
    except Exception as exc:
        return False, f"Не удалось скачать Ollama: {exc}"

    # Try 1: Silent install without elevation (works for per-user install)
    install_ok = False
    install_err = ""
    try:
        result = subprocess.run(
            [str(tmp_exe), "/S"],
            capture_output=True, text=True, timeout=180,
        )
        if result.returncode == 0:
            install_ok = True
        else:
            install_err = result.stderr.strip() or f"code {result.returncode}"
    except subprocess.TimeoutExpired:
        install_err = "Таймаут установки (180с)"
    except Exception as exc:
        install_err = str(exc)

    # Try 2: If silent install failed, try with UAC elevation
    if not install_ok:
        _logger.info("Silent install failed (%s), trying UAC elevation...", install_err)
        try:
            import ctypes
            # ShellExecuteW with "runas" verb triggers UAC prompt
            ret = ctypes.windll.shell32.ShellExecuteW(
                None, "runas", str(tmp_exe), "/S", None, 0  # SW_HIDE=0
            )
            # ShellExecuteW returns > 32 on success
            if ret > 32:
                # Wait for the installer to finish (poll for ollama.exe)
                deadline = time.time() + 180
                while time.time() < deadline:
                    if OLLAMA_BIN_PATH.exists():
                        install_ok = True
                        break
                    alt = Path(os.environ.get("PROGRAMFILES", "C:\\Program Files")) / "Ollama" / "ollama.exe"
                    if alt.exists():
                        install_ok = True
                        break
                    time.sleep(2)
            else:
                install_err = f"ShellExecute failed (code {ret})"
        except Exception as exc:
            install_err = f"UAC install failed: {exc}"

    tmp_exe.unlink(missing_ok=True)

    if not install_ok:
        return False, f"Не удалось установить Ollama: {install_err}"

    time.sleep(2)
    if not OLLAMA_BIN_PATH.exists():
        alt = Path(os.environ.get("PROGRAMFILES", "C:\\Program Files")) / "Ollama" / "ollama.exe"
        if not alt.exists():
            return False, "Ollama не найдена после установки."

    return True, "Ollama успешно установлена."


def launch_ollama() -> tuple[bool, str]:
    """Launch Ollama server. Returns (success, message)."""
    if is_ollama_running():
        return True, "Ollama уже запущена."

    binary = get_ollama_binary()
    if binary is None:
        if IS_WINDOWS:
            return False, "Ollama не установлена."
        if OLLAMA_APP_PATH.exists():
            try:
                subprocess.Popen(
                    ["open", str(OLLAMA_APP_PATH)],
                    stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                )
            except Exception as exc:
                return False, f"Не удалось запустить Ollama.app: {exc}"
        else:
            return False, "Ollama не установлена."
    else:
        try:
            subprocess.Popen(
                [binary, "serve"],
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            )
        except Exception as exc:
            return False, f"Не удалось запустить ollama serve: {exc}"

    deadline = time.time() + 20
    while time.time() < deadline:
        if is_ollama_running():
            return True, "Ollama запущена и готова к работе."
        time.sleep(0.5)

    return False, "Ollama запущена, но сервер не отвечает. Попробуйте ещё раз."


def pull_model(model: str, progress_callback=None) -> tuple[bool, str]:
    """Pull a model from Ollama registry. progress_callback(line) for each output line.
    Returns (success, message).
    """
    binary = get_ollama_binary()
    if binary is None:
        return False, "Ollama не установлена."

    try:
        proc = subprocess.Popen(
            [binary, "pull", model],
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
        )
        for line in proc.stdout:
            line = line.strip()
            if line and progress_callback:
                progress_callback(line)
        proc.wait(timeout=600)
        if proc.returncode == 0:
            return True, f"Модель {model} загружена."
        return False, f"Ошибка загрузки модели."
    except subprocess.TimeoutExpired:
        proc.kill()
        return False, f"Таймаут при загрузке {model}."
    except Exception as exc:
        return False, f"Ошибка: {exc}"


def full_install(progress_callback=None) -> tuple[bool, str]:
    """Full installation flow: download → install → launch.
    progress_callback(stage, detail) where stage is 'download', 'install', 'launch'.
    Returns (success, message).
    """
    if is_ollama_installed() and is_ollama_running():
        return True, "Ollama уже установлена и запущена."

    if not is_ollama_installed():
        if progress_callback:
            progress_callback("download", "Скачиваю Ollama...")
        ok, msg = download_ollama(
            progress_callback=lambda d, t: progress_callback("download_progress", f"{d}/{t}") if progress_callback else None
        )
        if not ok:
            return False, msg
        if progress_callback:
            progress_callback("install", "Ollama установлена.")

    if progress_callback:
        progress_callback("launch", "Запускаю Ollama...")
    ok, msg = launch_ollama()
    if not ok:
        return False, msg
    if progress_callback:
        progress_callback("done", "Ollama готова.")
    return True, msg
