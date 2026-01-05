# AI-analys av Remissyttranden

**Länsstyrelsen Västra Götaland**
Version: 1.0
Skapad: 2025-11-29

## Översikt

Detta system använder AI för att analysera och strukturera Länsstyrelsens historiska remissyttranden på statliga utredningar (SOU). Systemet:

- Extraherar metadata från PDF-dokument
- Identifierar vilka perspektiv som behandlas i varje yttrande
- **NYT: Kopplar yttranden till relevanta verksamhetsområden automatiskt**
- **NYT: Identifierar kopplingar till strategiska prioriteringar (Grön omställning, Civilt försvar, Demokrati)**
- **NYT: Föreslår saknade perspektiv baserat på verksamhetsområdeskontext**
- Möjliggör kunskapsåtervinning och jämförande analys
- Säkerställer konsistens i remissarbetet

### Version 2.0 - Uppdateringar 2025-11-30

Systemet har integrerats med kunskapsunderlag från Länsstyrelsens Årsredovisning 2024 och kan nu:
- Analysera yttranden i relation till Länsstyrelsens 10 verksamhetsområden
- Bedöma relevans med nyckelordsbaserad matchning
- Ge LLM kontext om verksamhetsområden för bättre relevansgradering
- Identifiera luckor i perspektivbehandling

Se [UPPDATERINGAR_2025-11-30.md](docs/UPPDATERINGAR_2025-11-30.md) för detaljer.

## Projektstruktur

```
remissanalys/
├── backend/              # Backend (FastAPI + Python)
│   ├── app/
│   │   ├── api/         # REST API endpoints
│   │   ├── core/        # Kärnfunktionalitet, konfiguration
│   │   ├── models/      # SQLAlchemy models
│   │   ├── services/    # Business logic
│   │   └── utils/       # Hjälpfunktioner
│   └── tests/           # Tester
├── frontend/            # Frontend (React + TypeScript)
│   └── src/
├── database/            # Databasschema och migrationer
│   ├── migrations/
│   └── schema.sql
├── docs/                # Dokumentation
│   ├── projektspecifikation_remissanalys.md
│   ├── api/            # API-dokumentation
│   └── user_guide/     # Användarguider
├── data/                # Data (ej i version control)
│   ├── raw_pdfs/       # Råa PDF-filer
│   ├── processed/      # Bearbetade filer
│   └── gold_standard/  # Guldstandard-korpus
├── scripts/             # Hjälpskript
└── .env                # Miljövariabler (ej i version control)
```

## Teknisk Stack

**Backend:**
- Python 3.11+
- FastAPI (REST API)
- SQLAlchemy (ORM)
- PostgreSQL (databas)
- Anthropic Claude API (LLM)

**PDF-bearbetning:**
- PyMuPDF (text-extraktion)
- pdfplumber (tabellextraktion)
- Tesseract OCR (skannade dokument)

**Frontend:**
- React + TypeScript
- shadcn/ui
- TanStack Query

## Snabbstart

### 1. Förutsättningar

- Python 3.11+
- PostgreSQL 14+
- Node.js 18+
- Anthropic API-nyckel

### 2. Installation

```bash
# Klona projektet
cd remissanalys

# Skapa virtuell miljö
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Installera beroenden
pip install -r backend/requirements.txt

# Konfigurera miljövariabler
cp .env.example .env
# Redigera .env med dina inställningar

# Skapa databas
psql -U postgres -c "CREATE DATABASE remissanalys;"
psql -U postgres -d remissanalys -f database/schema.sql
```

### 3. Kör backend

```bash
cd backend
uvicorn app.main:app --reload
```

API tillgängligt på: http://localhost:8000
API-dokumentation: http://localhost:8000/docs

### 4. Kör frontend

```bash
cd frontend
npm install
npm run dev
```

Frontend tillgänglig på: http://localhost:3000

## Utvecklingsprocess

Projektet följer en 7-fas implementation:

1. **Fas 1** (v1-3): Förberedelse - databas, guldstandard
2. **Fas 2** (v4-6): MVP - metadataextraktion
3. **Fas 3** (v7-10): Primära perspektiv
4. **Fas 4** (v11-13): Sekundära perspektiv
5. **Fas 5** (v14-16): Validering och skalning
6. **Fas 6** (v17-20): Användargränssnitt
7. **Fas 7** (v21-22): Driftsättning

Se `docs/projektspecifikation_remissanalys.md` för detaljer.

## Perspektiv som analyseras

**Primära (alltid):**
- Regional utveckling
- Juridiska aspekter
- Civilt försvar
- Demokrati

**Sekundära (kontextberoende):**
- Miljöpåverkan
- Barnperspektiv
- Jämställdhet
- Integration
- Kulturmiljö
- Folkhälsa
- Tillgänglighet
- Landsbygdsutveckling

**NYA - Verksamhetsområde-specifika:**
- Energiförsörjning och elektrifiering
- Infrastrukturutveckling
- Vattenmiljö och vattenförvaltning
- Livsmedelssäkerhet och djurskydd
- Jordbruk och areella näringar
- Bostadsförsörjning
- Samhällsplanering och markanvändning
- Viltförvaltning

**Totalt: 20 perspektiv** (4 primära, 16 sekundära)

## Kvalitetsmål

- Precision i perspektividentifiering: >85%
- F1-score: >0.82
- Reducerad researchtid: 40%

## Bidra

Se `docs/CONTRIBUTING.md` för riktlinjer.

## Licens

Intern användning - Länsstyrelsen Västra Götaland

## Kontakt

**Projektägare:** Länsstyrelsen Västra Götaland
**Avdelning:** Regional utveckling
