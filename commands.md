# StarTrade Commands

## Backend starten
```bash
cd backend
..\venv\Scripts\activate python -m uvicorn main:app --host 0.0.0.0 --port 8000 --no-reload
```

## License Keys generieren (EUR Preise)

### STARTER (7 Tage, €45)
```bash
venv\Scripts\python.exe generate_license_key.py --tier STARTER --duration 7 --price 45
```

### MONTHLY (30 Tage, €139)
```bash
venv\Scripts\python.exe generate_license_key.py --tier MONTHLY --duration 30 --price 139
```

### YEARLY (365 Tage, €1199)
```bash
venv\Scripts\python.exe generate_license_key.py --tier YEARLY --duration 365 --price 1199
```

### Keys auflisten
```bash
venv\Scripts\python.exe generate_license_key.py --list
```

### Nur unbenutzte Keys
```bash
venv\Scripts\python.exe generate_license_key.py --list --unused
```

## Aktuelle Test-Keys (EUR Preise)

- **STARTER (€45)**: `STARTRADE-STAR-PJB0PJZA9G8X`
- **MONTHLY (€139)**: `STARTRADE-MNTH-O1FQCOUB4RFY`
- **YEARLY (€1199)**: `STARTRADE-YEAR-SGBTWZB6AZH0`

---

## Korrekte 7 Währungspaare (Trainierte Modelle)

Die folgenden 7 Paare wurden trainiert und sind im System aktiv:

1. **EURUSD** - Euro / US Dollar
2. **GBPUSD** - British Pound / US Dollar
3. **USDJPY** - US Dollar / Japanese Yen
4. **AUDUSD** - Australian Dollar / US Dollar
5. **USDCAD** - US Dollar / Canadian Dollar
6. **NZDUSD** - New Zealand Dollar / US Dollar
7. **USDCHF** - US Dollar / Swiss Franc

**Hinweis**: XAUUSD (Gold) wurde durch USDCHF ersetzt!
