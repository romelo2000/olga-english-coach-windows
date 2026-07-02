# -*- mode: python ; coding: utf-8 -*-
"""PyInstaller spec for Olga English Coach Windows EXE."""

import sys
from pathlib import Path

block_cipher = None

# Source directory (where all .py files live)
src = Path(SPECPATH)

# Collect all Python source files as hidden imports
hidden_imports = [
    'customtkinter',
    'PIL',
    'PIL.Image',
    'PIL.ImageTk',
    'tkinter',
    'tkinter.ttk',
    'json',
    'hashlib',
    'hmac',
    'urllib.request',
    'urllib.error',
    'subprocess',
    'threading',
    'multiprocessing',
    'pathlib',
    'collections',
    'collections.OrderedDict',
    're',
    'time',
    'os',
    'sys',
    'logging',
    'shutil',
    'platform',
    'datetime',
    'argparse',
    'sqlite3',
    'csv',
    'io',
    'hashlib',
    'random',
    'textwrap',
    'string',
    'copy',
    'math',
    'itertools',
    'functools',
    'enum',
    'dataclasses',
    'typing',
    'html',
    'webbrowser',
    'winsound',
    'ctypes',
    'ctypes.windll',
    'zipfile',
]

# Data files (non-Python)
datas = [
    (str(src / 'assets'), 'assets'),
    (str(src / 'version.json'), '.'),
]

# Include freq_words modules
for mod in ['freq_words', 'freq_words2', 'freq_words3', 'freq_words4']:
    hidden_imports.append(mod)

# Include all game modules
for mod in ['contexto_game', 'detective_game', 'survival_game', 'taboo_game', 'time_loop_game', 'word_game', 'vocab_graph']:
    hidden_imports.append(mod)

# Include all core modules
for mod in ['app_paths', 'app_logger', 'analytics', 'coach', 'course', 'curriculum',
            'srs', 'ollama_client', 'ollama_installer', 'voice_toolkit',
            'license_manager', 'updater', 'ui_theme', 'ui_main',
            'setup_wizard', 'user_manual', 'worddb', 'wordbank',
            'wordbank_ext', 'wordbank_ext2', 'populate_db']:
    hidden_imports.append(mod)

a = Analysis(
    [str(src / 'app.py')],
    pathex=[str(src)],
    binaries=[],
    datas=datas,
    hiddenimports=hidden_imports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=['pyobjc', 'Quartz', 'AppKit', 'Foundation', 'Speech',
              'trackpad_scroll', 'voice_helper'],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='OlgaEnglishCoach',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=str(src / 'assets' / 'icon.ico') if (src / 'assets' / 'icon.ico').exists() else None,
)
