@echo off
echo ================================================================================
echo RUNNING ALL OPTIMIZATIONS
echo ================================================================================
echo.
echo This will run:
echo   1. Feature Selection (~10 minutes)
echo   2. Hyperparameter Optimization (~3-5 hours)
echo.
echo Total time: ~3-5 hours
echo ================================================================================
echo.

echo [1/2] Feature Selection...
python feature_selection.py
if %ERRORLEVEL% NEQ 0 (
    echo ERROR: Feature Selection failed!
    pause
    exit /b 1
)
echo.
echo ================================================================================
echo FEATURE SELECTION COMPLETE!
echo ================================================================================
echo.

echo [2/2] Hyperparameter Optimization...
echo This will take 3-5 hours. You can close this window and let it run.
echo.
python optimize_hyperparameters.py
if %ERRORLEVEL% NEQ 0 (
    echo ERROR: Hyperparameter Optimization failed!
    pause
    exit /b 1
)
echo.
echo ================================================================================
echo ALL OPTIMIZATIONS COMPLETE!
echo ================================================================================
echo.
echo Next steps:
echo   1. Run: python apply_optimization_results.py
echo   2. Run: python train_optimized.py
echo.
pause

