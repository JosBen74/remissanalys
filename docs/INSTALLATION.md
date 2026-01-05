# Installationsguide - Remissanalys

## Systemkrav

- Python 3.11 eller senare
- PostgreSQL 14 eller senare
- Node.js 18 eller senare
- Anthropic API-nyckel

## Steg-för-steg installation

### 1. Klona projektet

```bash
cd C:/Users/josef/remissanalys
```

### 2. Backend-installation

```bash
# Skapa virtuell miljö
python -m venv venv

# Aktivera virtuell miljö
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Installera beroenden
pip install -r backend/requirements.txt
```

### 3. Databas-setup

```bash
# Skapa databas
psql -U postgres -c "CREATE DATABASE remissanalys;"

# Kör schema
psql -U postgres -d remissanalys -f database/schema.sql
```

### 4. Miljövariabler

```bash
# Kopiera mall
cp .env.example .env

# Redigera .env och lägg till:
# - DATABASE_URL
# - ANTHROPIC_API_KEY
```

**Exempel .env:**
```
DATABASE_URL=postgresql://postgres:ditt_lösenord@localhost:5432/remissanalys
ANTHROPIC_API_KEY=sk-ant-...
```

### 5. Tesseract OCR (för skannade PDFer)

**Windows:**
1. Ladda ner från: https://github.com/UB-Mannheim/tesseract/wiki
2. Installera
3. Lägg till sökväg i .env:
   ```
   TESSERACT_PATH=C:/Program Files/Tesseract-OCR/tesseract.exe
   ```

**Linux (Ubuntu/Debian):**
```bash
sudo apt-get install tesseract-ocr tesseract-ocr-swe
```

**Mac:**
```bash
brew install tesseract tesseract-lang
```

### 6. Starta backend

```bash
cd backend
uvicorn app.main:app --reload
```

Backend körs på: http://localhost:8000
API-dokumentation: http://localhost:8000/docs

### 7. Frontend-installation (framtida fas)

```bash
cd frontend
npm install
npm run dev
```

## Verifiering

Kontrollera att allt fungerar:

```bash
# Testa databaskoppling
python -c "from backend.app.core.config import settings; print(settings.DATABASE_URL)"

# Testa API
curl http://localhost:8000/health
```

## Felsökning

### Problem: "ModuleNotFoundError"
**Lösning:** Kontrollera att virtuell miljö är aktiverad och beroenden installerade

### Problem: "psycopg2.OperationalError"
**Lösning:** Kontrollera DATABASE_URL i .env och att PostgreSQL körs

### Problem: "Anthropic API error"
**Lösning:** Verifiera ANTHROPIC_API_KEY i .env

## Nästa steg

Efter installation, se:
- `docs/USER_GUIDE.md` för användning
- `docs/API.md` för API-dokumentation
- `docs/projektspecifikation_remissanalys.md` för komplett specifikation
