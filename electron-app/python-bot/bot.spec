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

# Collect XGBoost DLLs
xgb_binaries = []
xgb_path = os.path.join(venv_site, 'xgboost', 'lib')
if os.path.exists(xgb_path):
    for f in os.listdir(xgb_path):
        if f.endswith('.dll'):
            src = os.path.join(xgb_path, f)
            xgb_binaries.append((src, 'xgboost/lib'))
            print(f"[BUILD] XGBoost DLL: {f}")

# Also check for xgboost.dll in package root
xgb_root = os.path.join(venv_site, 'xgboost')
if os.path.exists(xgb_root):
    for f in os.listdir(xgb_root):
        if f.endswith('.dll'):
            src = os.path.join(xgb_root, f)
            xgb_binaries.append((src, 'xgboost'))
            print(f"[BUILD] XGBoost DLL (root): {f}")

# Copy XGBoost DLL to multiple locations XGBoost searches
xgb_dll = os.path.join(venv_site, 'xgboost', 'lib', 'xgboost.dll')
if os.path.exists(xgb_dll):
    # Copy to root (.)
    xgb_binaries.append((xgb_dll, '.'))
    # Copy to lib/
    xgb_binaries.append((xgb_dll, 'lib'))
    # Copy to bin/
    xgb_binaries.append((xgb_dll, 'bin'))
    print(f"[BUILD] XGBoost DLL copied to: root, lib, bin")

# Copy XGBoost VERSION file (required by xgboost)
xgb_version = os.path.join(venv_site, 'xgboost', 'VERSION')
xgb_datas = []
if os.path.exists(xgb_version):
    xgb_datas.append((xgb_version, 'xgboost'))
    print(f"[BUILD] XGBoost VERSION file added")

print(f"XGBoost Binaries: {len(xgb_binaries)} files")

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
    'xau_rapid_scalper.py',
    'trading_sessions.py',  # Trading sessions module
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
    'numpy._core',
    'numpy._core.multiarray',
    'numpy._core._multiarray_umath',
    'numpy.core',
    'numpy.core.multiarray',
    'sklearn',
    'sklearn.ensemble',
    'sklearn.tree',
    'sklearn.linear_model',
    'sklearn.preprocessing',
    'sklearn.utils._weight_vector',
    'joblib',
    'requests',
    'bs4',
    'lxml',
    'lxml.etree',
    'scipy',
    'scipy.special',
    'scipy.stats',
    'scipy.signal',
    'scipy.ndimage',
    'xgboost',
    'lightgbm',
    'sklearn.ensemble._hist_gradient_boosting',
    'trading_sessions',
]

a = Analysis(
    ['bot_main.py'],
    pathex=[],
    binaries=mt5_binaries + xgb_binaries,
    datas=model_files + mt5_datas + xgb_datas,
    hiddenimports=hidden_imports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=['xgboost_hook.py'],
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

