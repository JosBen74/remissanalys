# Fullstack Installation & Användning - Remissanalys

Komplett guide för att sätta upp och köra hela remissanalys-systemet.

## Översikt

Systemet består av:
- **Backend (FastAPI + PostgreSQL)**: AI-generering, databas, PDF-processing
- **Frontend (React + TypeScript + Vite)**: Användargränssnitt
- **AI (Anthropic Claude)**: 28-perspektivsanalys och remissvar-generering

## Systemkrav

- Python 3.9+
- Node.js 18+
- PostgreSQL 14+
- Anthropic API-nyckel

## Installation

### 1. Klona/navigera till projektet

```bash
cd C:\Users\josef\remissanalys
```

### 2. Backend-setup

#### 2.1 Skapa virtual environment

```bash
cd backend
python -m venv venv
```

**Windows:**
```bash
venv\Scripts\activate
```

**Linux/Mac:**
```bash
source venv/bin/activate
```

#### 2.2 Installera Python-dependencies

```bash
pip install -r requirements.txt
```

#### 2.3 Konfigurera miljövariabler

Skapa `.env`-fil i `backend/`-mappen:

```bash
# Kopiera från exempel
copy .env.example .env
```

Redigera `.env` med dina värden:

```env
# App
APP_NAME="Remissanalys API"
APP_VERSION="1.0.0"
DEBUG=True

# Database
DATABASE_URL=postgresql://user:password@localhost:5432/remissanalys

# Anthropic API
ANTHROPIC_API_KEY=sk-ant-api03-...
ANTHROPIC_MODEL=claude-3-5-sonnet-20241022

# CORS
CORS_ORIGINS=["http://localhost:3000"]

# Logging
LOG_LEVEL=INFO
```

#### 2.4 Sätt upp PostgreSQL-databas

```sql
-- Logga in i PostgreSQL
psql -U postgres

-- Skapa databas
CREATE DATABASE remissanalys;

-- Skapa användare (valfritt)
CREATE USER remissanalys_user WITH PASSWORD 'your_password';
GRANT ALL PRIVILEGES ON DATABASE remissanalys TO remissanalys_user;
```

#### 2.5 Kör databasmigrationer

```bash
# Initiera Alembic (om inte redan gjort)
alembic init alembic

# Kör migrationer
alembic upgrade head
```

#### 2.6 Ladda perspektivkatalog

```bash
python scripts/seed_database.py
```

Detta laddar 28-perspektivsmodellen (version 3.0) i databasen.

#### 2.7 Starta backend

```bash
uvicorn app.main:app --reload
```

Backend körs nu på `http://localhost:8000`

Testa med:
```bash
curl http://localhost:8000/health
```

### 3. Frontend-setup

#### 3.1 Installera Node-dependencies

```bash
cd ../frontend
npm install
```

#### 3.2 Starta frontend

```bash
npm run dev
```

Frontend körs nu på `http://localhost:3000`

## Användning

### Via GUI (Rekommenderat)

1. Öppna `http://localhost:3000` i webbläsaren
2. Följ 5-stegs-processen:
   - **Steg 1**: Ladda upp SOU-PDF
   - **Steg 2**: Fyll i kontext (erfarenheter, referenser, etc.)
   - **Steg 3**: Generera remissvar med AI
   - **Steg 4**: Validera med checklista
   - **Steg 5**: Exportera

### Via Python-script

För batch-processing eller automatisering:

```bash
cd backend

# Generera från PDF
python scripts/generate_remissvar.py \
  --pdf "data/raw_pdfs/SOU_2024_29.pdf" \
  --output "output/remissvar.md"

# Generera med kontext
python scripts/generate_remissvar.py \
  --pdf "data/raw_pdfs/SOU_2024_29.pdf" \
  --context "context/produktivitet_context.json" \
  --output "output/remissvar.md"
```

### Via API direkt

#### Ladda upp PDF

```bash
curl -X POST "http://localhost:8000/api/remissvar/upload-pdf" \
  -F "file=@path/to/sou.pdf"
```

#### Generera remissvar

```bash
curl -X POST "http://localhost:8000/api/remissvar/generate" \
  -H "Content-Type: application/json" \
  -d '{
    "sou_text": "...",
    "context": {
      "erfarenheter": ["..."],
      "referenser": ["..."],
      "prioriterade_forslag": ["..."]
    }
  }'
```

## Projektstruktur

```
remissanalys/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   └── routes/
│   │   │       └── remissvar_generator.py  # API endpoints
│   │   ├── core/
│   │   │   └── config.py                    # Konfiguration
│   │   ├── data/
│   │   │   ├── perspektiv_katalog_utokad.json  # 28 perspektiv
│   │   │   ├── lardomar_remissvar.md           # Best practices
│   │   │   └── valideringschecklista_remissvar.md  # Checklista
│   │   ├── models/                          # SQLAlchemy-modeller
│   │   ├── services/
│   │   │   └── pdf_processor.py             # PDF-processing
│   │   └── main.py                          # FastAPI app
│   ├── scripts/
│   │   ├── generate_remissvar.py            # CLI-generering
│   │   └── seed_database.py                 # Ladda perspektiv
│   ├── requirements.txt
│   └── .env
│
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── RemissvarGenerator.tsx       # Huvudkomponent
│   │   │   ├── PDFUpload.tsx                # PDF-upload
│   │   │   ├── ContextForm.tsx              # Kontext-formulär
│   │   │   ├── RemissvarPreview.tsx         # Generering/preview
│   │   │   ├── ValidationChecklist.tsx      # Validering
│   │   │   └── ExportOptions.tsx            # Export
│   │   ├── services/
│   │   │   └── api.ts                       # API-anrop
│   │   ├── types/
│   │   │   └── index.ts                     # TypeScript-typer
│   │   └── App.tsx
│   ├── package.json
│   └── vite.config.ts
│
├── data/
│   └── raw_pdfs/                            # Träningsdata (remissexempel)
│       ├── Batch1/
│       └── Batch2/
│
└── FULLSTACK_GUIDE.md                       # Denna fil
```

## Arbetsflöde

### 1. Utveckla och testa

```bash
# Terminal 1: Backend
cd backend
uvicorn app.main:app --reload

# Terminal 2: Frontend
cd frontend
npm run dev
```

### 2. Lägga till nya perspektiv

Redigera `backend/app/data/perspektiv_katalog_utokad.json` och kör:

```bash
python scripts/seed_database.py
```

### 3. Uppdatera lärdomar

Redigera `backend/app/data/lardomar_remissvar.md`

AI:n laddar detta automatiskt vid varje generering.

### 4. Uppdatera checklista

Redigera `backend/app/data/valideringschecklista_remissvar.md`

Hämtas via `/api/remissvar/checklist`

## Best Practices

### För AI-generering

1. **Ge kontext**: Ju mer kontext, desto bättre resultat
2. **Använd exempel**: Referera till specifika projekt (t.ex. "Järnvägen Göteborg-Borås")
3. **Kvantifiera**: Inkludera siffror och mätbara resultat
4. **Balansera**: För varje kritik, ge en positiv kommentar

### För validering

1. **Granska noggrant**: AI:n är ett verktyg, inte en ersättning
2. **Komplettera**: Lägg till specifika exempel från verksamheten
3. **Faktagranska**: Kontrollera alla påståenden och siffror
4. **Ton-check**: Säkerställ lösningsorienterat språk

### För export

1. **Formatera i Word**: Använd Länsstyrelsens officiella mall
2. **Lägg till logotyp**: Länsstyrelsens logga
3. **Datumstämpla**: Lägg till datum och diarienummer
4. **Granska juridiskt**: Låt jurist granska innan sändning

## Felsökning

### Backend startar inte

**Problem**: `ModuleNotFoundError`
**Lösning**:
```bash
pip install -r requirements.txt
```

**Problem**: `Database connection failed`
**Lösning**: Kontrollera DATABASE_URL i `.env` och att PostgreSQL körs

### Frontend startar inte

**Problem**: `EADDRINUSE: port 3000 already in use`
**Lösning**:
```bash
# Hitta process
netstat -ano | findstr :3000

# Döda process (Windows)
taskkill /PID <PID> /F
```

### AI-generering misslyckas

**Problem**: `Invalid API key`
**Lösning**: Kontrollera ANTHROPIC_API_KEY i `.env`

**Problem**: `Token limit exceeded`
**Lösning**: Minska SOU-texten (se `build_prompt()` i `generate_remissvar.py`)

### PDF-uppladdning fungerar inte

**Problem**: `No text extracted`
**Lösning**:
- Kontrollera att PDF inte är en bild-PDF (behöver OCR)
- Installera Tesseract för OCR: https://github.com/tesseract-ocr/tesseract

## Produktion

### Backend-deployment

```bash
# Bygg container
docker build -t remissanalys-backend .

# Kör
docker run -p 8000:8000 \
  -e DATABASE_URL=... \
  -e ANTHROPIC_API_KEY=... \
  remissanalys-backend
```

### Frontend-deployment

```bash
# Bygg
npm run build

# Dist-mappen innehåller statiska filer
# Deploya till nginx, Apache, eller S3
```

## Support

För frågor eller problem:
1. Kontrollera denna guide
2. Läs `frontend/README.md` och `backend/README.md`
3. Granska logs:
   - Backend: Console-output
   - Frontend: Browser DevTools (F12)

## Uppdateringar

### Uppdatera dependencies

**Backend:**
```bash
pip install --upgrade -r requirements.txt
```

**Frontend:**
```bash
npm update
```

### Migrera databas

Efter ändringar i modeller:

```bash
# Skapa migration
alembic revision --autogenerate -m "Description"

# Kör migration
alembic upgrade head
```

## Licens

Internt projekt för Länsstyrelsen Västra Götaland.

---

**Version:** 1.0
**Senast uppdaterad:** 2025-11-30
