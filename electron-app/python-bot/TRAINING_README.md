# 🚀 StarTrade AI - Model Training Guide
cd C:\Users\angel\Desktop\startrade\electron-app && rmdir /s /q dist 2>nul & npm run electron-pack
## Overview

Es gibt drei Training-Scripts:

| Script | Version | Empfehlung |
|--------|---------|------------|
| `TRAIN_PRODUCTION_MODELS.py` | V1 | ❌ Alt, braucht externe APIs |
| `TRAIN_IMPROVED_MODELS.py` | V2 | ⚠️ Okay, schnell aber basic |
| **`TRAIN_ULTIMATE_V3.py`** | **V3** | **✅ EMPFOHLEN - Beste Ergebnisse** |

---

## 🏆 ULTIMATE V3 Training (Empfohlen)

### Was es macht:
- 📊 **100.000 Bars** von MT5 (~1 Jahr Daten)
- 📈 **Multi-Timeframe**: 5M + 15M + 1H + 4H + Daily
- 🔧 **300+ Features** (Technical, Volume, Momentum, etc.)
- 🎯 **Verbessertes Labeling** (nur starke Signale, R/R > 1.5)
- ⚡ **Optuna Optimization** (Hyperparameter-Tuning)
- 🤖 **6 Models**: XGBoost, LightGBM, Random Forest, Gradient Boosting, LSTM, Stacking Ensemble

### So startest du das Training:

```
1. Öffne MetaTrader 5 und logge dich ein
2. Navigiere zu: C:\Users\angel\Desktop\startrade\electron-app\python-bot\
3. Doppelklicke: START_ULTIMATE_V3_TRAINING.bat
4. Warte 45-90 Minuten
5. Nach dem Training: ACTIVATE_V3_MODELS.bat
```

### Erwartete Ergebnisse:

| Metrik | Aktuell (V1) | Nach V3 Training |
|--------|--------------|------------------|
| Accuracy | 58-62% | **65-72%** |
| F1 Score | ~0.55 | **0.62-0.70** |
| Signal-Qualität | OK | **Deutlich besser** |

---

## Datei-Struktur

```
python-bot/
├── models/
│   ├── production/          # Aktive Models (werden vom Bot verwendet)
│   ├── production_v3/       # V3 Training Output
│   └── production_backup/   # Backup der alten Models
│
├── TRAIN_ULTIMATE_V3.py     # Bestes Training Script
├── START_ULTIMATE_V3_TRAINING.bat
├── ACTIVATE_V3_MODELS.bat
│
├── production_model_loader.py    # Lädt Models für den Bot
├── production_feature_engineer.py # Erstellt Features
└── trading_bot.py               # Haupt-Trading-Logik
```

---

## FAQ

### Wie lange dauert das Training?
Mit Ryzen AI 9: **45-90 Minuten**

### Muss MT5 während des Trainings laufen?
**Ja!** Die Daten werden direkt von MT5 geholt.

### Kann ich das Training abbrechen?
Ja, mit **Ctrl+C**. Bereits trainierte Symbole bleiben erhalten.

### Was wenn ein Symbol fehlschlägt?
Das Script macht mit dem nächsten Symbol weiter. Am Ende gibt es eine Zusammenfassung.

### Wie aktiviere ich die neuen Models?
Nach dem Training: `ACTIVATE_V3_MODELS.bat` ausführen.

### Kann ich zu den alten Models zurück?
Ja: `xcopy models\production_backup models\production /E /I /Y`

---

## Troubleshooting

### "MT5 not connected"
→ Öffne MetaTrader 5 und logge dich ein

### "Not enough data"
→ Prüfe ob das Symbol in MT5 verfügbar ist

### "CUDA not available"
→ Kein Problem! LSTM läuft auch auf CPU, nur langsamer.

### "Module not found"
→ Führe aus: `pip install xgboost lightgbm optuna torch`

---

## Kontakt

Bei Problemen: Cursor Chat öffnen und fragen! 🚀

