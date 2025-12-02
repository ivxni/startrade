#!/usr/bin/env python3
"""Test MT5 connection directly"""

import sys
import json

print("=== MT5 Connection Test ===", file=sys.stderr)
print(f"Python: {sys.version}", file=sys.stderr)

try:
    import MetaTrader5 as mt5
    print(f"MetaTrader5 version: {mt5.__version__}", file=sys.stderr)
except ImportError as e:
    print(f"ERROR: Cannot import MetaTrader5: {e}", file=sys.stderr)
    print(json.dumps({"error": f"MetaTrader5 import failed: {e}"}))
    sys.exit(1)

print("Initializing MT5...", file=sys.stderr)
if not mt5.initialize():
    error = mt5.last_error()
    print(f"ERROR: MT5 initialize failed: {error}", file=sys.stderr)
    print(json.dumps({"error": f"MT5 initialize failed: {error}"}))
    sys.exit(1)

print("MT5 initialized successfully!", file=sys.stderr)

# Try to login
login = 667292
password = "Acelkupd132!"
server = "BlackBullMarkets-Demo"

print(f"Logging in to {server} with account {login}...", file=sys.stderr)
authorized = mt5.login(login, password=password, server=server)

if not authorized:
    error = mt5.last_error()
    print(f"ERROR: Login failed: {error}", file=sys.stderr)
    mt5.shutdown()
    print(json.dumps({"error": f"Login failed: {error}"}))
    sys.exit(1)

print("Login successful!", file=sys.stderr)

# Get account info
account_info = mt5.account_info()
if account_info:
    result = {
        "success": True,
        "balance": account_info.balance,
        "equity": account_info.equity,
        "currency": account_info.currency,
        "server": account_info.server,
        "name": account_info.name
    }
    print(f"Account balance: {account_info.balance} {account_info.currency}", file=sys.stderr)
else:
    result = {"error": "Failed to get account info"}

mt5.shutdown()
print(json.dumps(result))

