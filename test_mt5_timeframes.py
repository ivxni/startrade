# -*- coding: utf-8 -*-
"""
Test welche MT5 Timeframe-Daten tatsächlich verfügbar sind
"""

import MetaTrader5 as mt5
from datetime import datetime, timedelta
import pandas as pd

print("="*70)
print("  MT5 TIMEFRAME VERFÜGBARKEIT TEST")
print("="*70)
print()

# Initialize MT5
if not mt5.initialize():
    print("[ERROR] MT5 konnte nicht initialisiert werden!")
    print("Stelle sicher, dass MT5 läuft und verbunden ist.")
    exit()

print("[OK] MT5 verbunden!")
print(f"Broker: {mt5.account_info().company}")
print()

# Test Symbol
symbol = "EURUSD"
print(f"Test-Symbol: {symbol}")
print()

# Timeframes zum Testen
timeframes = {
    'M1 (1 Minute)': mt5.TIMEFRAME_M1,
    'M5 (5 Minuten)': mt5.TIMEFRAME_M5,
    'M15 (15 Minuten)': mt5.TIMEFRAME_M15,
    'H1 (1 Stunde)': mt5.TIMEFRAME_H1,
    'H4 (4 Stunden)': mt5.TIMEFRAME_H4,
    'D1 (1 Tag)': mt5.TIMEFRAME_D1
}

# Teste verschiedene Zeiträume
test_periods = [
    ('1 Monat', 30),
    ('3 Monate', 90),
    ('6 Monate', 180),
    ('1 Jahr', 365),
    ('3 Jahre', 1095)
]

print("="*70)
print("VERFÜGBARE DATEN PRO TIMEFRAME:")
print("="*70)
print()

for tf_name, tf in timeframes.items():
    print(f"\n{tf_name}:")
    print("-" * 60)
    
    for period_name, days in test_periods:
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        
        rates = mt5.copy_rates_range(symbol, tf, start_date, end_date)
        
        if rates is not None and len(rates) > 0:
            df = pd.DataFrame(rates)
            df['time'] = pd.to_datetime(df['time'], unit='s')
            actual_days = (df['time'].max() - df['time'].min()).days
            
            print(f"  {period_name:12} -> OK {len(rates):6,} Kerzen ({actual_days} Tage tatsaechlich)")
        else:
            print(f"  {period_name:12} -> KEINE DATEN")

print()
print("="*70)
print("EMPFEHLUNG FÜR PRODUCTION TRAINING:")
print("="*70)
print()

# Teste optimal verfügbare Zeiträume
optimal_periods = {}

for tf_name, tf in timeframes.items():
    best_days = 0
    for days in [30, 60, 90, 180, 365, 730, 1095]:
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        rates = mt5.copy_rates_range(symbol, tf, start_date, end_date)
        
        if rates is not None and len(rates) > 100:  # Mindestens 100 Kerzen
            best_days = days
    
    if best_days > 0:
        years = best_days / 365
        print(f"{tf_name:20} -> {best_days:4} Tage ({years:.1f} Jahre) verfuegbar")
        optimal_periods[tf_name] = best_days
    else:
        print(f"{tf_name:20} -> NICHT VERFUEGBAR")

print()
print("="*70)
print("VORGESCHLAGENE FIX:")
print("="*70)
print()
print("Ändere production_data_collector.py:")
print()
print("Alte Zeile 233:")
print('  start_date = end_date - timedelta(days=years*365)  # 3 Jahre')
print()
print("Neue Lösung - unterschiedliche Zeiträume pro Timeframe:")
print('  if timeframe in ["5m", "15m"]:')
print('      days = 90  # Nur 3 Monate für M5/M15')
print('  elif timeframe in ["1h", "4h"]:')
print('      days = 365  # 1 Jahr für H1/H4')
print('  else:')
print('      days = years * 365  # 3 Jahre für D1')
print('  start_date = end_date - timedelta(days=days)')

mt5.shutdown()

print()
print("="*70)
print("Test abgeschlossen!")
print("="*70)

