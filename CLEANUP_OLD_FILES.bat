@echo off
echo ========================================
echo StarTrade - Alte Dateien Bereinigung
echo ========================================
echo.
echo WARNUNG: Dieses Script loescht veraltete Dateien!
echo Stelle sicher, dass du ein Backup erstellt hast!
echo.
pause

echo.
echo Loesche veraltete Dokumentation...
del /Q "ADAPTIVE_TRAINING_RESULTS.md" 2>nul
del /Q "ADVANCED_CONCEPTS.md" 2>nul
del /Q "ADVANCED_OPTIMIZATIONS.md" 2>nul
del /Q "AI_LEARNING_SYSTEM.md" 2>nul
del /Q "ALL_SYSTEMS_OVERVIEW.md" 2>nul
del /Q "AUTO_TRADING_GUIDE.md" 2>nul
del /Q "BACKEND_SETUP.md" 2>nul
del /Q "CHANGELOG.md" 2>nul
del /Q "CHECK_BOT_STATUS.md" 2>nul
del /Q "CURRENCY_FORMATTING_INFO.md" 2>nul
del /Q "DEMO_RESULTS_TRACKER.md" 2>nul
del /Q "ELECTRON_APP_SUMMARY.md" 2>nul
del /Q "ELECTRON_SETUP_GUIDE.md" 2>nul
del /Q "FINAL_SETUP_COMPLETE.md" 2>nul
del /Q "FRONTEND_AUTH_SETUP.md" 2>nul
del /Q "INSTALLATION_HILFE.md" 2>nul
del /Q "LIVE_DATA_FIX.md" 2>nul
del /Q "MODEL_ANALYSIS_REPORT.md" 2>nul
del /Q "MODEL_OPTIMIZATION_GUIDE.md" 2>nul
del /Q "MT5_QUICK_START.md" 2>nul
del /Q "MT5_SETUP_GUIDE.md" 2>nul
del /Q "MULTI_SYMBOL_RESULTS.md" 2>nul
del /Q "MULTI_SYMBOL_TRADING.md" 2>nul
del /Q "NEUE_FEATURES.md" 2>nul
del /Q "NEW_FEATURES_V2.md" 2>nul
del /Q "NEW_FEATURES_V3.md" 2>nul
del /Q "OPTIMIZATION_RESULTS.md" 2>nul
del /Q "PHASE1_AGGRESSIVE_DEMO.md" 2>nul
del /Q "PHASE1_GUIDE.md" 2>nul
del /Q "PRODUCTION_TRAINING_GUIDE.md" 2>nul
del /Q "PROFESSIONAL_TRAINING_GUIDE.md" 2>nul
del /Q "QUICK_START_AI_LEARNING.md" 2>nul
del /Q "QUICK_START_V2.md" 2>nul
del /Q "QUICK_START_V3.md" 2>nul
del /Q "QUICKSTART.md" 2>nul
del /Q "README_PRODUCTION_TRAINING.md" 2>nul
del /Q "READY_TO_START.md" 2>nul
del /Q "RESTART_APP.md" 2>nul
del /Q "SCALPING_QUICK_START.md" 2>nul
del /Q "SCALPING_SYSTEM.md" 2>nul
del /Q "SETUP_GUIDE.md" 2>nul
del /Q "START_HIER.md" 2>nul
del /Q "START_TRAINING.md" 2>nul
del /Q "TIKTOK_BIO_OPTIONS.md" 2>nul
del /Q "TRADINGVIEW_SETUP.md" 2>nul
del /Q "training_analysis.md" 2>nul
del /Q "TRAINING_COMPARISON.md" 2>nul
del /Q "TRAINING_OPTIONS.md" 2>nul
del /Q "TRAINING_SUMMARY.md" 2>nul
del /Q "USER_GUIDE.md" 2>nul
del /Q "V3_LIVE_TRADING_READY.md" 2>nul
del /Q "WEB_SETUP.md" 2>nul

echo.
echo Loesche veraltete Batch-Dateien...
del /Q "auto_retrain_models.bat" 2>nul
del /Q "backtest_daytrading.bat" 2>nul
del /Q "backtest_ultimate.bat" 2>nul
del /Q "erste_schritte.bat" 2>nul
del /Q "fix_install.bat" 2>nul
del /Q "fix_venv_install.bat" 2>nul
del /Q "install_advanced_features.bat" 2>nul
del /Q "install_new_features.bat" 2>nul
del /Q "optimize_models.bat" 2>nul
del /Q "run_all_optimizations.bat" 2>nul
del /Q "run_backtest.bat" 2>nul
del /Q "run_example.bat" 2>nul
del /Q "SCHNELL_FIX.bat" 2>nul
del /Q "setup_all_symbols.bat" 2>nul
del /Q "setup_electron_app.bat" 2>nul
del /Q "setup.bat" 2>nul
del /Q "start_24_7_trading.bat" 2>nul
del /Q "START_AGGRESSIVE_DEMO.bat" 2>nul
del /Q "START_AUTO_TRADING.bat" 2>nul
del /Q "start_electron_dev.bat" 2>nul
del /Q "start_scalping_bot.bat" 2>nul
del /Q "start_signal_bot.bat" 2>nul
del /Q "START_TRADING_NOW.bat" 2>nul
del /Q "START_TRAINING.bat" 2>nul
del /Q "test_ai_learning.bat" 2>nul
del /Q "test_all_models.bat" 2>nul
del /Q "test_live_fix.bat" 2>nul
del /Q "test_scalping.bat" 2>nul
del /Q "collect_1m_data.bat" 2>nul
del /Q "collect_3years_data.bat" 2>nul
del /Q "collect_6months.bat" 2>nul
del /Q "collect_and_train_gold_audusd.bat" 2>nul
del /Q "collect_daytrading_data.bat" 2>nul
del /Q "reload_all_data.bat" 2>nul
del /Q "train_daytrading_walkforward.bat" 2>nul
del /Q "train_gold_audusd.bat" 2>nul
del /Q "train_ultimate.bat" 2>nul
del /Q "train_v2_models.bat" 2>nul
del /Q "train_v3_models.bat" 2>nul
del /Q "train_with_all_features.bat" 2>nul

echo.
echo Loesche veraltete Python Training Scripts...
del /Q "train_v2_ultimate.py" 2>nul
del /Q "train_v3_adaptive.py" 2>nul
del /Q "train_v3_fast.py" 2>nul
del /Q "train_v3_optimized.py" 2>nul
del /Q "train_v3_ultimate.py" 2>nul
del /Q "train_v3_with_existing_data.py" 2>nul
del /Q "train_ultimate.py" 2>nul
del /Q "train_lightweight.py" 2>nul
del /Q "train_optimized.py" 2>nul
del /Q "train_regression_models.py" 2>nul
del /Q "train_remaining_auto.py" 2>nul
del /Q "train_remaining_symbols.py" 2>nul
del /Q "train_scalping_model.py" 2>nul
del /Q "train_single_symbol.py" 2>nul
del /Q "train_ultra_light.py" 2>nul
del /Q "train_usdjpy_optimized.py" 2>nul
del /Q "retrain_eur_gbp_v3.py" 2>nul

echo.
echo Loesche veraltete Datensammlungs-Scripts...
del /Q "collect_5m_data.py" 2>nul
del /Q "collect_60days_period.py" 2>nul
del /Q "collect_6months_data.py" 2>nul
del /Q "collect_all_symbols_5m.py" 2>nul
del /Q "collect_gold_audusd_data.py" 2>nul
del /Q "collect_historical_data.py" 2>nul
del /Q "collect_scalping_data.py" 2>nul
del /Q "collect_usdcad_nzdusd_data.py" 2>nul
del /Q "download_historical_data.py" 2>nul

echo.
echo Loesche veraltete Analyse/Test Scripts...
del /Q "analyze_models_production.py" 2>nul
del /Q "analyze_usdjpy.py" 2>nul
del /Q "apply_optimization_results.py" 2>nul
del /Q "check_1h_models.py" 2>nul
del /Q "check_adaptive_models.py" 2>nul
del /Q "check_all_models.py" 2>nul
del /Q "check_models.py" 2>nul
del /Q "check_new_models.py" 2>nul
del /Q "check_optimization_progress.py" 2>nul
del /Q "check_training_logs.py" 2>nul
del /Q "check_training_status.py" 2>nul
del /Q "debug_features.py" 2>nul
del /Q "diagnose_models.py" 2>nul
del /Q "feature_selection.py" 2>nul
del /Q "get_model_accuracies.py" 2>nul
del /Q "improve_weak_models.py" 2>nul
del /Q "quick_model_check.py" 2>nul
del /Q "test_ai_learning.py" 2>nul
del /Q "test_live_data.py" 2>nul
del /Q "test_scalping_strategy.py" 2>nul
del /Q "test_single_load.py" 2>nul
del /Q "test_train_audusd.py" 2>nul

echo.
echo Loesche veraltete Bot-Dateien...
del /Q "auto_trader_mt5.py" 2>nul
del /Q "scalping_bot.py" 2>nul
del /Q "signal_bot.py" 2>nul
del /Q "auto_retrain_models.py" 2>nul
del /Q "backtest_ultimate.py" 2>nul
del /Q "start_hyperparameter_optimization.py" 2>nul

echo.
echo Loesche sonstige veraltete Dateien...
del /Q "best_model.pth" 2>nul
del /Q "feature_importance_EURUSD_1h.csv" 2>nul
del /Q "feature_importance_plot_EURUSD_1h.png" 2>nul
del /Q "selected_features.json" 2>nul
del /Q "training_summary.csv" 2>nul
del /Q "advanced_tuning.py" 2>nul
del /Q "copy_electron_files.bat" 2>nul
del /Q "3.3.2" 2>nul
del /Q "optimize_hyperparameters.py" 2>nul
del /Q "train_all_symbols.py" 2>nul
del /Q "test_mt5_connection.py" 2>nul
del /Q "test_mt5_symbols.py" 2>nul

echo.
echo ========================================
echo Bereinigung abgeschlossen!
echo ========================================
echo.
echo HINWEIS: Alte AI-Modelle wurden NICHT geloescht.
echo Um Speicherplatz zu sparen, loesche manuell alte Modelle in models/
echo Behalte nur die 2-3 neuesten Modelle pro Symbol.
echo.
pause

