# Backend Setup & Testing

## Backend starten

1. **Terminal öffnen** im `backend` Ordner
2. **Backend starten**:
   ```bash
   cd backend
   python main.py
   ```
   
   Oder mit dem Start-Script:
   ```bash
   start.bat    # Windows
   # oder
   ./start.sh   # Linux/Mac
   ```

3. **Backend läuft auf**: `http://localhost:8000`
4. **API Docs**: `http://localhost:8000/docs`

## Login/Register testen

### Option 1: Über die Website
1. Backend muss laufen (siehe oben)
2. Website öffnen: `http://localhost:3000`
3. Auf "Get Started" oder "Register" klicken
4. Account erstellen mit:
   - Name
   - Email
   - Passwort (mind. 8 Zeichen, 1 Zahl, 1 Großbuchstabe)
5. Nach erfolgreicher Registrierung wirst du automatisch eingeloggt

### Option 2: Manuell mit API Docs
1. Öffne `http://localhost:8000/docs`
2. Gehe zu `/api/auth/register`
3. Klicke auf "Try it out"
4. Füge Test-Daten ein:
   ```json
   {
     "name": "Test User",
     "email": "test@example.com",
     "password": "TestPass123"
   }
   ```
5. Klicke auf "Execute"
6. Du bekommst einen Token zurück

## Login testen
1. Gehe zu `/api/auth/login` in den API Docs
2. Verwende die gleichen Credentials:
   ```json
   {
     "email": "test@example.com",
     "password": "TestPass123"
   }
   ```

## Datenbank
- **Type**: JSON-basiert (einfach für den Start)
- **Location**: `backend/data/users.json`
- **Passwörter**: Werden mit bcrypt gehasht gespeichert

## Wichtige Endpoints

| Endpoint | Methode | Beschreibung |
|----------|---------|--------------|
| `/api/auth/register` | POST | Neuen User registrieren |
| `/api/auth/login` | POST | User einloggen |
| `/api/auth/me` | GET | Aktuellen User Info (benötigt Token) |
| `/health` | GET | Backend Health Check |

## Fehlersuche

### "Unable to connect to server"
- ✅ Backend läuft auf Port 8000
- ✅ CORS ist aktiviert für `http://localhost:3000`
- ✅ Keine Firewall blockiert Port 8000

### "Email already registered"
- User existiert bereits
- Verwende eine andere Email oder lösche `backend/data/users.json`

### Token Issues
- Token wird 30 Tage gespeichert in `localStorage`
- Zum Ausloggen: `localStorage.clear()` in Browser Console

