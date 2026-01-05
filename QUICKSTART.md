# Snabbstart - Remissanalys

## Installation i 5 steg

### 1. Klona/Navigera till projektet
```bash
cd C:/Users/josef/remissanalys
```

### 2. Skapa virtuell miljö och installera beroenden
```bash
python -m venv venv
venv\Scripts\activate
pip install -r backend/requirements.txt
```

### 3. Konfigurera miljövariabler
```bash
copy .env.example .env
```

Redigera `.env` och sätt:
```
DATABASE_URL=postgresql://postgres:DITT_LÖSENORD@localhost:5432/remissanalys
ANTHROPIC_API_KEY=sk-ant-DIN_NYCKEL
```

### 4. Skapa databas
```bash
python scripts/setup_database.py
```

Eller manuellt:
```bash
psql -U postgres -c "CREATE DATABASE remissanalys;"
psql -U postgres -d remissanalys -f database/schema.sql
```

### 5. Starta applikationen
```bash
cd backend
uvicorn app.main:app --reload
```

Backend körs nu på: **http://localhost:8000**

API-dokumentation: **http://localhost:8000/docs**

## Verifiera installation

```bash
python scripts/test_setup.py
```

## Testa API

```bash
# Health check
curl http://localhost:8000/health

# Förväntat svar:
# {"status":"healthy","version":"1.0.0"}
```

## Projektstruktur

```
remissanalys/
├── backend/              # Backend (FastAPI + Python)
│   ├── app/
│   │   ├── api/         # REST API endpoints
│   │   ├── core/        # Konfiguration
│   │   ├── models/      # SQLAlchemy models
│   │   ├── services/    # Business logic
│   │   │   ├── pdf_processor.py    # PDF-extraktion
│   │   │   └── llm_analyzer.py     # LLM-analys
│   │   └── main.py      # FastAPI app
│   └── requirements.txt
├── database/
│   └── schema.sql       # PostgreSQL schema
├── docs/
│   ├── INSTALLATION.md  # Fullständig installationsguide
│   ├── API.md          # API-dokumentation
│   └── USER_GUIDE.md   # Användarguide
├── scripts/
│   ├── setup_database.py
│   └── test_setup.py
├── .env.example         # Mall för miljövariabler
└── README.md
```

## Nästa steg

### Fas 1 - Implementera PDF-uppladdning:
1. Skapa API-endpoint för uppladdning: `backend/app/api/routes/yttranden.py`
2. Testa PDF-extraktion
3. Verifiera databas-lagring

### Fas 2 - Implementera perspektivanalys:
1. Konfigurera Anthropic API
2. Testa LLM-analys på ett dokument
3. Implementera batch-analys

### Fas 3 - Frontend (framtida):
1. React-app i `frontend/`
2. Integration med backend API

## Dokumentation

- **Installation:** `docs/INSTALLATION.md`
- **API:** `docs/API.md` eller http://localhost:8000/docs
- **Användning:** `docs/USER_GUIDE.md`
- **Projektspecifikation:** `docs/projektspecifikation_remissanalys.md`

## Support

- Tekniska problem: Se `docs/INSTALLATION.md`
- Bidra: Se `docs/CONTRIBUTING.md`

## Checklista

- [ ] Python 3.11+ installerat
- [ ] PostgreSQL 14+ installerat och igång
- [ ] Virtuell miljö skapad
- [ ] Beroenden installerade (`pip install -r backend/requirements.txt`)
- [ ] `.env` konfigurerad med DATABASE_URL och ANTHROPIC_API_KEY
- [ ] Databas skapad och schema laddat
- [ ] `python scripts/test_setup.py` körs utan fel
- [ ] Backend startar: `uvicorn app.main:app --reload`
- [ ] API svarar: `curl http://localhost:8000/health`

**Lycka till med projektet!**
