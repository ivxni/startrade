# -*- mode: python ; coding: utf-8 -*-

import os
import sys
from PyInstaller.utils.hooks import collect_data_files, collect_submodules

block_cipher = None

# Collect all model files
model_path = os.path.join(os.getcwd(), 'models', 'production')
model_files = []
if os.path.exists(model_path):
    for root, dirs, files in os.walk(model_path):
        for file in files:
            if file.endswith(('.pkl', '.joblib', '.json', '.txt')):
                src = os.path.join(root, file)
                dest = os.path.join('models', 'production', os.path.relpath(src, model_path))
                model_files.append((src, os.path.dirname(dest)))

# Collect local Python modules
local_modules = [
    'production_model_loader.py',
    'production_feature_engineer.py',
    'production_data_collector.py',
    'position_manager.py',
    'news_filter.py',
    'performance_tracker.py',
    'pandas_ta_compat.py',
    'trading_bot.py'
]

for module in local_modules:
    module_path = os.path.join(os.getcwd(), module)
    if os.path.exists(module_path):
        model_files.append((module_path, '.'))

# Collect all submodules
hidden_imports = [
    'MetaTrader5',
    'pandas',
    'numpy',
    'sklearn',
    'sklearn.ensemble',
    'sklearn.tree',
    'sklearn.linear_model',
    'sklearn.preprocessing',
    'joblib',
    'requests',
    'bs4',
    'lxml',
    'lxml.etree',
    'scipy',
    'scipy.special',
    'scipy.stats',
]

a = Analysis(
    ['bot_main.py'],
    pathex=[],
    binaries=[],
    datas=model_files,
    hiddenimports=hidden_imports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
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
    name='StarTradeBot',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=True,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=None  # You can add an icon here if you want
)

