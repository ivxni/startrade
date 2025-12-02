# -*- mode: python ; coding: utf-8 -*-

"""
MT5Helper - FOLDER BUILD for MetaTrader5 compatibility
This creates a folder with the executable + all DLLs
"""

import os
import sys

# Find MetaTrader5 package
venv_site = os.path.join(os.getcwd(), 'venv', 'Lib', 'site-packages')
mt5_path = os.path.join(venv_site, 'MetaTrader5')

# Collect MetaTrader5 files
mt5_binaries = []
mt5_datas = []

if os.path.exists(mt5_path):
    for f in os.listdir(mt5_path):
        src = os.path.join(mt5_path, f)
        if f.endswith('.pyd'):
            # .pyd must stay in MetaTrader5 subfolder
            mt5_binaries.append((src, 'MetaTrader5'))
        elif f.endswith('.py'):
            mt5_datas.append((src, 'MetaTrader5'))
    print(f"[BUILD] MT5 binaries: {len(mt5_binaries)} files")
    print(f"[BUILD] MT5 datas: {len(mt5_datas)} files")

a = Analysis(
    ['mt5_helper.py'],
    pathex=[venv_site],
    binaries=mt5_binaries,
    datas=mt5_datas,
    hiddenimports=[
        'MetaTrader5',
        'numpy',
        'numpy._core',
        'numpy._core.multiarray',
        'numpy._core._multiarray_umath',
        'numpy.core',
        'numpy.core.multiarray',
        'pandas',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)

pyz = PYZ(a.pure)

# Create EXE (without binaries - those go in COLLECT)
exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,  # IMPORTANT: Don't include in EXE
    name='MT5Helper',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=True,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)

# COLLECT all dependencies into a folder
coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=False,
    upx_exclude=[],
    name='MT5Helper',  # Creates dist/MT5Helper/ folder
)
