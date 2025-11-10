# Analyse: Zu löschende Dateien im StarTrade Projekt

## 📊 Zusammenfassung
- **Alte AI Modelle**: ~130 veraltete .pkl Dateien
- **Alte Training Scripts**: ~50 veraltete Python-Dateien
- **Alte Dokumentation**: ~40 veraltete .md Dateien
- **Alte Batch-Dateien**: ~30 veraltete .bat Dateien
- **Geschätzte Speicherersparnis**: 5-10 GB

---

## 🗑️ KATEGORIE 1: Alte AI Modelle (models/)

### Zu löschen - Alte Versionen (behalten nur neueste):
- Alle `scalping_5m` Modelle außer den neuesten vom 05.11.2024
- Alle `ultimate_v3` Modelle außer den neuesten pro Symbol
- Alle `regression` Modelle (veraltet)
- Alle `v3_fast` und `v3_adaptive` (veraltet)
- Spezifische alte Modelle:
  - `EURUSD_random_forest_*.pkl` (alt)
  - `EURUSD_xgboost_*.pkl` (alt)
  - `EURUSD_ensemble_ultimate_*.pkl` (alt)
  - `rl_agent_USDJPY_TEST.pkl` (Test-Datei)

**Empfehlung**: Behalte nur die 2-3 neuesten Modelle pro Symbol

---

## 🗑️ KATEGORIE 2: Veraltete Training Scripts

### Zu löschen:
```
- train_v2_models.bat (veraltet)
- train_v3_models.bat (veraltet)
- train_v2_ultimate.py (veraltet)
- train_v3_adaptive.py (veraltet)
- train_v3_fast.py (veraltet)
- train_v3_optimized.py (veraltet)
- train_v3_ultimate.py (veraltet)
- train_v3_with_existing_data.py (veraltet)
- train_ultimate.py (veraltet)
- train_ultimate.bat (veraltet)
- train_daytrading_walkforward.bat (veraltet)
- train_gold_audusd.bat (veraltet)
- train_lightweight.py (veraltet)
- train_optimized.py (veraltet)
- train_regression_models.py (veraltet)
- train_remaining_auto.py (veraltet)
- train_remaining_symbols.py (veraltet)
- train_scalping_model.py (veraltet)
- train_single_symbol.py (veraltet)
- train_ultra_light.py (veraltet)
- train_usdjpy_optimized.py (veraltet)
- train_with_all_features.bat (veraltet)
- retrain_eur_gbp_v3.py (veraltet)
```

**Behalten**:
- `TRAIN_PRODUCTION_MODELS.py` (aktuell)
- `train_professional_models.py` (aktuell)

---

## 🗑️ KATEGORIE 3: Veraltete Datensammlungs-Scripts

### Zu löschen:
```
- collect_1m_data.bat (veraltet)
- collect_3years_data.bat (veraltet)
- collect_5m_data.py (veraltet)
- collect_60days_period.py (veraltet)
- collect_6months_data.py (veraltet)
- collect_6months.bat (veraltet)
- collect_all_symbols_5m.py (veraltet)
- collect_and_train_gold_audusd.bat (veraltet)
- collect_daytrading_data.bat (veraltet)
- collect_gold_audusd_data.py (veraltet)
- collect_historical_data.py (veraltet)
- collect_scalping_data.py (veraltet)
- collect_usdcad_nzdusd_data.py (veraltet)
- download_historical_data.py (veraltet)
- reload_all_data.bat (veraltet)
```

**Behalten**:
- `production_data_collector.py` (aktuell)

---

## 🗑️ KATEGORIE 4: Veraltete Analyse/Test Scripts

### Zu löschen:
```
- analyze_models_production.py (veraltet)
- analyze_usdjpy.py (veraltet)
- apply_optimization_results.py (veraltet)
- check_1h_models.py (veraltet)
- check_adaptive_models.py (veraltet)
- check_all_models.py (veraltet)
- check_models.py (veraltet)
- check_new_models.py (veraltet)
- check_optimization_progress.py (veraltet)
- check_training_logs.py (veraltet)
- check_training_status.py (veraltet)
- debug_features.py (veraltet)
- diagnose_models.py (veraltet)
- feature_selection.py (veraltet)
- get_model_accuracies.py (veraltet)
- improve_weak_models.py (veraltet)
- quick_model_check.py (veraltet)
- test_ai_learning.py (veraltet)
- test_live_data.py (veraltet)
- test_scalping_strategy.py (veraltet)
- test_single_load.py (veraltet)
- test_train_audusd.py (veraltet)
```

---

## 🗑️ KATEGORIE 5: Veraltete Batch-Dateien

### Zu löschen:
```
- auto_retrain_models.bat (veraltet)
- backtest_daytrading.bat (veraltet)
- backtest_ultimate.bat (veraltet)
- erste_schritte.bat (veraltet)
- fix_install.bat (veraltet)
- fix_venv_install.bat (veraltet)
- install_advanced_features.bat (veraltet)
- install_new_features.bat (veraltet)
- optimize_models.bat (veraltet)
- run_all_optimizations.bat (veraltet)
- run_backtest.bat (veraltet)
- run_example.bat (veraltet)
- SCHNELL_FIX.bat (veraltet)
- setup_all_symbols.bat (veraltet)
- setup_electron_app.bat (veraltet)
- setup.bat (veraltet)
- start_24_7_trading.bat (veraltet)
- START_AGGRESSIVE_DEMO.bat (veraltet)
- START_AUTO_TRADING.bat (veraltet)
- start_electron_dev.bat (veraltet)
- start_hyperparameter_optimization.py (veraltet)
- start_scalping_bot.bat (veraltet)
- start_signal_bot.bat (veraltet)
- START_TRADING_NOW.bat (veraltet)
- START_TRAINING.bat (veraltet)
- test_ai_learning.bat (veraltet)
- test_all_models.bat (veraltet)
- test_live_fix.bat (veraltet)
- test_scalping.bat (veraltet)
```

**Behalten**:
- `start_api_server.bat` (aktuell)
- `start_auto_trader.bat` (aktuell)

---

## 🗑️ KATEGORIE 6: Veraltete Dokumentation

### Zu löschen:
```
- 24_7_TRADING_GUIDE.md
- ACTIVE_MODEL_INFO.md
- ADAPTIVE_TRAINING_RESULTS.md
- ADVANCED_CONCEPTS.md
- ADVANCED_OPTIMIZATIONS.md
- AI_LEARNING_SYSTEM.md
- ALL_SYSTEMS_OVERVIEW.md
- AUTO_TRADING_GUIDE.md
- BACKEND_SETUP.md
- CHANGELOG.md
- CHECK_BOT_STATUS.md
- CURRENCY_FORMATTING_INFO.md
- DEMO_RESULTS_TRACKER.md
- ELECTRON_APP_SUMMARY.md
- ELECTRON_SETUP_GUIDE.md
- FINAL_SETUP_COMPLETE.md
- FRONTEND_AUTH_SETUP.md
- INSTALLATION_HILFE.md
- LIVE_DATA_FIX.md
- MODEL_ANALYSIS_REPORT.md
- MODEL_OPTIMIZATION_GUIDE.md
- MT5_QUICK_START.md
- MT5_SETUP_GUIDE.md
- MULTI_SYMBOL_RESULTS.md
- MULTI_SYMBOL_TRADING.md
- NEUE_FEATURES.md
- NEW_FEATURES_V2.md
- NEW_FEATURES_V3.md
- OPTIMIZATION_RESULTS.md
- PHASE1_AGGRESSIVE_DEMO.md
- PHASE1_GUIDE.md
- PRODUCTION_TRAINING_GUIDE.md
- PROFESSIONAL_TRAINING_GUIDE.md
- QUICK_START_AI_LEARNING.md
- QUICK_START_V2.md
- QUICK_START_V3.md
- QUICKSTART.md
- README_PRODUCTION_TRAINING.md
- READY_TO_START.md
- RESTART_APP.md
- SCALPING_QUICK_START.md
- SCALPING_SYSTEM.md
- SETUP_GUIDE.md
- START_HIER.md
- START_TRAINING.md
- TIKTOK_BIO_OPTIONS.md
- TRADINGVIEW_SETUP.md
- training_analysis.md
- TRAINING_COMPARISON.md
- TRAINING_OPTIONS.md
- TRAINING_SUMMARY.md
- USER_GUIDE.md
- V3_LIVE_TRADING_READY.md
- WEB_SETUP.md
```

**Behalten**:
- `README.md` (Haupt-Readme)
- `ARCHITECTURE.md` (wichtig)

---

## 🗑️ KATEGORIE 7: Veraltete Bot-Dateien

### Zu löschen:
```
- auto_trader_mt5.py (veraltet)
- scalping_bot.py (veraltet)
- signal_bot.py (veraltet)
```

**Behalten**:
- `main.py` (aktueller Bot)
- `api_server.py` (aktuell)

---

## 🗑️ KATEGORIE 8: Sonstige veraltete Dateien

### Zu löschen:
```
- best_model.pth (alt)
- feature_importance_EURUSD_1h.csv (alt)
- feature_importance_plot_EURUSD_1h.png (alt)
- selected_features.json (alt)
- training_summary.csv (alt)
- advanced_tuning.py (veraltet)
- backtest_ultimate.py (veraltet)
- copy_electron_files.bat (veraltet)
- 3.3.2 (unbekannte Datei)
```

---

## ✅ WICHTIG: Zu BEHALTEN

### Aktuelle Production Dateien:
- `TRAIN_PRODUCTION_MODELS.py`
- `production_data_collector.py`
- `production_feature_engineer.py`
- `production_deep_learning_model.py`
- `production_hyperparameter_optimizer.py`
- `train_professional_models.py`

### Aktuelle Bot Dateien:
- `main.py`
- `api_server.py`
- `start_api_server.bat`
- `start_auto_trader.bat`

### Wichtige Config/Setup:
- `requirements.txt`
- `README.md`
- `ARCHITECTURE.md`
- `config/` (Ordner)
- `backend/` (Ordner)
- `web/` (Ordner)
- `electron-app/` (Ordner)

### Daten & Logs:
- `data/` (Ordner - behalten)
- `logs/` (Ordner - behalten)
- `models/` (Ordner - nur neueste Modelle behalten)

---

## 🎯 Empfohlene Vorgehensweise

1. **Backup erstellen** (wichtig!)
2. Alte Modelle löschen (behalte nur 2-3 neueste pro Symbol)
3. Veraltete Training Scripts löschen
4. Veraltete Dokumentation löschen
5. Veraltete Batch-Dateien löschen
6. Test durchführen, ob alles noch funktioniert

**Geschätzte Speicherersparnis**: 5-10 GB

