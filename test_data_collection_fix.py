# -*- coding: utf-8 -*-
"""
Teste ob M5/M15 Daten jetzt korrekt gesammelt werden
"""

from production_data_collector import ProductionDataCollector

print("="*70)
print("  TEST: M5/M15 DATENSAMMLUNG NACH FIX")
print("="*70)
print()

collector = ProductionDataCollector()

# Teste nur die Market Data Sammlung
symbol = "EURUSD"
years = 3  # Das ist der Standard-Parameter

print(f"Teste {symbol} Datensammlung...")
print()

# Sammle nur Market Data (nicht alles)
market_data = collector._collect_market_data(symbol, years)

print()
print("="*70)
print("ERGEBNIS:")
print("="*70)
print()

for tf, df in market_data.items():
    if df is not None and not df.empty:
        print(f"[OK] {tf:4} -> {len(df):6,} Kerzen gesammelt")
    else:
        print(f"[FEHLER] {tf:4} -> KEINE DATEN")

print()

if '5m' in market_data and not market_data['5m'].empty:
    print("[SUCCESS] M5 Daten werden jetzt von MT5 geholt! ✓")
else:
    print("[WARNING] M5 Daten fehlen noch")

if '15m' in market_data and not market_data['15m'].empty:
    print("[SUCCESS] M15 Daten werden jetzt von MT5 geholt! ✓")
else:
    print("[WARNING] M15 Daten fehlen noch")

print()
print("="*70)

