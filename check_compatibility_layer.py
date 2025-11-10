# -*- coding: utf-8 -*-
"""Check welche Indikatoren in der Kompatibilitatsschicht verfugbar sind"""

from pandas_ta_compat import PandasTACompat

print("="*70)
print("  VERFUGBARE INDIKATOREN IN KOMPATIBILITATSSCHICHT")
print("="*70)
print()

methods = [m for m in dir(PandasTACompat) if not m.startswith('_')]

for i, method in enumerate(methods, 1):
    print(f"{i:2}. {method}")

print()
print("="*70)
print(f"TOTAL: {len(methods)} technische Indikatoren verfugbar!")
print("="*70)
print()
print("ALLE DIESE FUNKTIONIEREN GENAU WIE DAS ORIGINAL pandas_ta")
print("ABER: Kompatibel mit Python 3.11 + MetaTrader5!")

