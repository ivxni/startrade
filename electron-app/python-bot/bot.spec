# -*- mode: python ; coding: utf-8 -*-

import os
import sys
import site
from PyInstaller.utils.hooks import collect_data_files, collect_submodules

block_cipher = None

# Find MetaTrader5 package path
venv_site = os.path.join(os.getcwd(), 'venv', 'Lib', 'site-packages')
mt5_path = os.path.join(venv_site, 'MetaTrader5')

# Manually collect MetaTrader5 files
mt5_binaries = []
mt5_datas = []

if os.path.exists(mt5_path):
    for f in os.listdir(mt5_path):
        src = os.path.join(mt5_path, f)
        if f.endswith('.pyd'):
            mt5_binaries.append((src, 'MetaTrader5'))
        elif f.endswith('.py') and f != '__init__.py':
            pass  # Skip other py files
    # Add __init__.py
    init_file = os.path.join(mt5_path, '__init__.py')
    if os.path.exists(init_file):
        mt5_datas.append((init_file, 'MetaTrader5'))

print(f"MT5 Binaries: {mt5_binaries}")
print(f"MT5 Datas: {mt5_datas}")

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
    'trading_bot.py',
    'test_mt5.py'  # MT5 connection test script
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
    binaries=mt5_binaries,
    datas=model_files + mt5_datas,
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

