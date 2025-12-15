# StarTrade AI V4.5 "Evolution" - Master Dokumentation

**Version:** 4.5.0 (Evolution Build)  
**Datum:** 10. Dezember 2025  
**Status:** Production Ready

---

## Inhaltsverzeichnis

1. [Teil 1: Das Produkt (Product Overview)](#teil-1-das-produkt)
2. [Teil 2: Die Trading-Intelligenz (The Bot Brain)](#teil-2-die-trading-intelligenz)
3. [Teil 3: Development & Technik (Architecture)](#teil-3-development--technik)

---

## Teil 1: Das Produkt

### Übersicht
StarTrade AI ist ein institutioneller High-Frequency & Swing-Trading Bot, der moderne Machine Learning Algorithmen (Ensemble Learning) nutzt, um Währungsbewegungen im Forex-Markt vorherzusagen. Anders als klassische Indikator-Bots, die starr auf RSI oder MACD reagieren, "lernt" StarTrade aus 100.000+ historischen Datenpunkten und passt sich dynamisch an.

### Key Features (USPs)
*   **KI-gestützte Präzision:** Nutzt ein "Voting System" aus XGBoost und LightGBM für maximale Trefferquote (bis zu 91% Peak Accuracy).
*   **Hybrid-Strategie:** Kombiniert Scalping (kurzfristig) mit Swing-Trading-Elementen.
*   **Vollautomatisch:** 24/5 Betrieb ohne menschliches Eingreifen.
*   **Risiko-Schutz:** Eingebauter Schutz gegen News-Events, hohe Spreads und Markt-Crashs.
*   **Einfache Bedienung:** Modernes Dashboard (Electron App), das komplexe Daten verständlich visualisiert.

### Unterstützte Währungspaare (V4.5 Optimized)
Die KI wurde spezifisch für folgende Paare trainiert und hyper-optimiert:
*   **EURUSD** (Der Klassiker, hohe Liquidität)
*   **GBPUSD** (Volatil, gut für Breakouts)
*   **USDJPY** (Trendstark)
*   **AUDUSD, USDCAD, NZDUSD, USDCHF** (Ergänzende Majors)

---

## Teil 2: Die Trading-Intelligenz

Hier liegt das Herzstück des Systems. V4.5 "Evolution" unterscheidet sich massiv von Vorgängerversionen durch **"Smart Logic"**.

### 1. Die KI-Modelle (Ensemble Learning)
Statt sich auf ein Modell zu verlassen, nutzen wir ein **Ensemble**:
*   **XGBoost (Extreme Gradient Boosting):** Exzellent darin, komplexe, nicht-lineare Muster in Preisdaten zu erkennen.
*   **LightGBM (Light Gradient Boosting Machine):** Schneller und effizienter bei großen Datenmengen, fängt Nuancen auf, die XGBoost übersehen könnte.
*   **Voting Classifier (Soft Voting):** Beide Modelle geben eine Wahrscheinlichkeit ab. Der "Supreme Court" entscheidet basierend auf dem Durchschnitt.

### 2. Feature Engineering (300+ Faktoren)
Der Bot schaut nicht nur auf den Preis. Er analysiert pro Tick über 300 Faktoren, darunter:
*   **Technische Indikatoren:** RSI, MACD, Bollinger Bands, ATR, ADX, Ichimoku, Moving Averages.
*   **Pattern Recognition:** Doji, Hammer, Engulfing Patterns (Candlestick-Muster).
*   **Statistische Features:** Z-Scores, Log-Returns, Schiefe (Skewness), Wölbung (Kurtosis).
*   **Zeit-Features:** Markt-Sessions (London, NY, Tokyo), Wochentag, Stunde.
*   **Intermarket-Daten:** Korrelationen zwischen Paaren.

*Hinweis: Durch "Feature Selection" (RandomForest) werden nur die relevantesten ~80 Features pro Währungspaar genutzt, um "Overfitting" zu vermeiden.*

### 3. Smart Logic & Filter (Das "Sicherheitsnetz")
KI allein reicht nicht. Wir haben logische Filter implementiert, die schlechte KI-Signale blockieren:

*   **Dynamic Confidence System:**
    *   Passt die benötigte Sicherheitsschwelle an den Markt an.
    *   *Ranging Market (Seitwärts):* KI braucht nur 55% Confidence.
    *   *Trending Market (Starker Trend):* KI braucht 65-70% Confidence für Counter-Trend Trades.
*   **Market Regime Filter (ADX):**
    *   Nutzt den Average Directional Index (ADX).
    *   Ist der ADX > 30, herrscht ein starker Trend. Der Bot wird vorsichtiger bei Umkehr-Wetten (Reversals).
*   **Global Trend Confirmation (Currency Confluence):**
    *   Bevor z.B. EURUSD gekauft wird, prüft der Bot: "Ist der USD *generell* gerade schwach?" (Checkt USDJPY, USDCHF, USDCAD).
    *   Verhindert Trades gegen den globalen Marktffluss.
*   **Volatility Breakout Sniper (VBO):**
    *   Erkennt extreme Bollinger-Band-Squeezes.
    *   Wenn der Preis ausbricht, ignoriert er "HOLD" Signale der KI und folgt dem Ausbruch (Momentum-Strategie).
*   **Laggard Hunter (Korrelations-Arbitrage):**
    *   Mathematische Strategie: Wenn EURUSD steigt, aber GBPUSD noch nicht, wettet der Bot darauf, dass GBPUSD "aufholt".

---

## Teil 3: Development & Technik

### Architektur-Stack
*   **Frontend (UI):** React.js (Vite), Electron (Desktop Wrapper), TailwindCSS.
*   **Backend (Brain):** Python 3.11.
*   **Bridge:** MetaTrader 5 (MT5) Terminal (lokal installiert).
*   **Communication:** Node.js `child_process` spawnt Python. Kommunikation über `stdout` (JSON-Streams).

### Projekt-Struktur
```
startrade/
├── electron-app/           # Hauptanwendung
│   ├── src/                # React Frontend Code
│   ├── python-bot/         # Das Python "Gehirn"
│   │   ├── models/         # Trainierte .joblib Modelle (Production)
│   │   ├── trading_bot.py  # Hauptlogik (Loop, MT5 Connection)
│   │   ├── TRAIN_ULTIMATE_V4.py # Trainings-Script (Optuna + Ensemble)
│   │   └── mt5_helper.py   # Hilfsfunktionen
│   └── main.js             # Electron Main Process
└── web/                    # Landing Page (Marketing Website)
```

### KI-Training Workflow (How to Train)
1.  **Script:** `electron-app/python-bot/TRAIN_ULTIMATE_V4.py`
2.  **Prozess:**
    *   Verbindet zu MT5.
    *   Lädt 100.000 M1 (1-Minute) Kerzen.
    *   Berechnet 300+ Features.
    *   **Labeling:** Definiert "Erfolg" als: *In den nächsten 120 Minuten Profit >= Spread + 5 Pips UND kein StopLoss.*
    *   **Optimierung:** Startet Optuna Trials (15-30 Stück), um die perfekten Parameter (Learning Rate, Tiefe) für XGBoost und LightGBM zu finden.
    *   **Speichern:** Exportiert Scaler, Feature-Listen und Modelle in den `models/production` Ordner.

### Deployment & Build
Das Projekt wird in eine einzige ausführbare Datei (`.exe`) kompiliert.
1.  **Python Build:** `pyinstaller` verpackt das Python-Skript inkl. aller Libs (pandas, sklearn, xgboost) in eine `/dist/bot.exe`.
2.  **Electron Build:** `electron-builder` verpackt die React App und inkludiert die `bot.exe` als Ressource.
3.  **Ergebnis:** Eine `StarTrade Setup.exe`, die auf jedem Windows-PC mit MT5 läuft.

### Wichtige Befehle
*   `npm start` (in electron-app): Startet Dev-Modus.
*   `python TRAIN_ULTIMATE_V4.py`: Startet das KI-Training.
*   `npm run electron-pack`: Erstellt den Production Build.

