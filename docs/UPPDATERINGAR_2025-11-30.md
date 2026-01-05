# Uppdateringar 2025-11-30: Integration av Kunskapsunderlag

## Sammanfattning

Remissanalys-appen har uppdaterats med kunskapsunderlag från Länsstyrelsens Årsredovisning 2024. Systemet har nu förmåga att:

1. Identifiera relevanta verksamhetsområden baserat på textinnehåll
2. Koppla yttranden till Länsstyrelsens strategiska prioriteringar
3. Förbättra relevansgradering av perspektiv med verksamhetsområdeskontext
4. Föreslå saknade perspektiv baserat på verksamhetsområden

---

## Genomförda uppdateringar

### 1. Databasmodeller (`backend/app/models/database.py`)

**Nya tabeller:**
- `verksamhetsområde` - Länsstyrelsens 10 verksamhetsområden
- `strategisk_prioritering` - De tre strategiska prioriteringarna (Grön omställning, Civilt försvar, Demokrati)
- `yttrande_verksamhetsområde` - Koppling mellan yttranden och verksamhetsområden
- `yttrande_prioritering` - Koppling mellan yttranden och strategiska prioriteringar
- `perspektiv_verksamhetsområde` - Definierar vilka perspektiv som är relevanta för vilka verksamhetsområden

**Funktionalitet:**
- Automatisk nyckelordsbaserad identifiering av verksamhetsområden
- Relevansgradering (Hög/Medelhög/Låg)
- Spårbarhet av automatisk vs manuell identifiering

---

### 2. Utökad perspektivkatalog (`backend/app/data/perspektiv_katalog_utokad.json`)

**Utökad från 12 till 20 perspektiv:**

**Nya verksamhetsområde-specifika perspektiv:**
- Energiförsörjning och elektrifiering
- Infrastrukturutveckling
- Vattenmiljö och vattenförvaltning
- Livsmedelssäkerhet och djurskydd
- Jordbruk och areella näringar
- Bostadsförsörjning
- Samhällsplanering och markanvändning
- Viltförvaltning

**Metadata:**
- Varje perspektiv kopplat till relevanta verksamhetsområden
- Relevans_nivå: Alltid, Ofta, Ibland, Sällan

---

### 3. Verksamhetsområden och strategiska prioriteringar (`backend/app/data/verksamhetsomraden_seed.json`)

**10 verksamhetsområden från Årsredovisning 2024:**
1. Övrig förvaltning och trafikföreskrifter
2. Livsmedelskontroll, djurskydd och veterinära frågor
3. Regional tillväxt och infrastrukturplanering
4. Hållbar samhällsplanering och boende
5. Energi och klimat
6. Kulturmiljö
7. Samhällsskydd och beredskap
8. Naturvård och miljöskydd
9. Areella näringar
10. Folkhälsa, jämställdhet, integration m.m.

**För varje verksamhetsområde:**
- Beskrivning och kärnuppgifter
- Nyckelord kategoriserade efter prioritet (högprioritet, medel, låg)
- Viktning för relevansbedömning
- Prioritet (Hög/Medelhög/Låg)

**3 strategiska prioriteringar:**
1. Grön omställning
2. Civilt försvar
3. Demokrati

---

### 4. LLM-analyzer uppdaterad (`backend/app/services/llm_analyzer.py`)

**Nya funktioner:**
- Inkluderar verksamhetsområdeskontext i prompts
- Informerar LLM om Länsstyrelsens strategiska prioriteringar
- Förbättrad relevansgradering baserat på verksamhetsområden
- Utökad promptlängd (10 000 tecken istället för 8 000)

**Nya parametrar:**
- `verksamhetsområden: List[str]` - Relevanta verksamhetsområden för yttrandet
- `strategiska_prioriteringar: List[str]` - Strategiska prioriteringar att beakta

**Förbättrad prompt:**
- Ger LLM kontext om Länsstyrelsens uppdrag
- Kopplar perspektivanalys till verksamhetsområden
- Bättre vägledning för relevansgradering av frånvarande perspektiv

---

### 5. Ny service: Verksamhetsområdesanalys (`backend/app/services/verksamhetsomrade_analyzer.py`)

**Huvudfunktionalitet:**

#### `analyze_text(text: str) -> Dict`
Analyserar text för att identifiera relevanta verksamhetsområden och strategiska prioriteringar.

**Poängsystem för nyckelordsmatchning:**
- Högprioritet: 10 poäng per match
- Medel: 5 poäng per match
- Låg: 2 poäng per match

**Relevansbed ömning:**
- Hög: score >= 30 ELLER (score >= 15 OCH prioritet == "Hög")
- Medelhög: score >= 10
- Låg: score > 0

#### `suggest_missing_perspectives()`
Föreslår perspektiv som borde ha behandlats men saknas baserat på:
- Primära perspektiv (bör alltid behandlas)
- Sekundära perspektiv relevanta för identifierade verksamhetsområden

#### `get_relevant_perspectives()`
Hämtar relevanta perspektiv för ett specifikt verksamhetsområde.

---

### 6. Databasmigrering (`database/migrations/002_add_verksamhetsomraden.sql`)

SQL-script för att skapa nya tabeller med:
- Constraints för dataintegritet
- Index för prestanda
- Triggers för updated_at
- Kommentarer för dokumentation

---

### 7. Seed-script (`scripts/seed_database.py`)

Python-script för att ladda seed-data till databasen:
- Verksamhetsområden med nyckelord
- Strategiska prioriteringar
- Perspektivkatalog
- Kopplingar perspektiv <-> verksamhetsområden

**Användning:**
```bash
python scripts/seed_database.py
```

---

### 8. Konfiguration uppdaterad (`backend/app/core/config.py`)

**Nya inställningar:**

```python
# Verksamhetsområdesanalys
ENABLE_VERKSAMHETSOMRADE_ANALYSIS: bool = True
KEYWORD_MATCH_THRESHOLD: int = 10
AUTO_IDENTIFY_VERKSAMHETSOMRADEN: bool = True
STRATEGISKA_PRIORITERINGAR: List[str] = [
    "Grön omställning",
    "Civilt försvar",
    "Demokrati"
]

# Perspektivanalys
ENABLE_ENHANCED_RELEVANCE: bool = True
SUGGEST_MISSING_PERSPECTIVES: bool = True
```

---

## Användningsexempel

### Exempel 1: Analysera ett yttrande med verksamhetsområdeskontext

```python
from app.services.llm_analyzer import LLMAnalyzer
from app.services.verksamhetsomrade_analyzer import VerksamhetsomradeAnalyzer

# Extrahera text från PDF
text = pdf_processor.extract_text(pdf_path)["text"]

# Identifiera verksamhetsområden
vo_analyzer = VerksamhetsomradeAnalyzer()
vo_analys = vo_analyzer.analyze_text(text)

relevanta_områden = [v["namn"] for v in vo_analys["verksamhetsområden"][:3]]
strategiska_prio = [p["namn"] for p in vo_analys["strategiska_prioriteringar"]]

# Analysera perspektiv med kontext
llm_analyzer = LLMAnalyzer()
resultat = llm_analyzer.analyze_perspective(
    text=text,
    perspektiv_namn="Energiförsörjning och elektrifiering",
    perspektiv_beskrivning="...",
    indikatorer=["..."],
    verksamhetsområden=relevanta_områden,
    strategiska_prioriteringar=strategiska_prio
)
```

### Exempel 2: Föreslå saknade perspektiv

```python
# Hämta behandlade perspektiv från databas
behandlade = ["Regional utveckling", "Juridiska aspekter"]

# Läs in alla perspektiv
with open("app/data/perspektiv_katalog_utokad.json") as f:
    alla_perspektiv = json.load(f)["perspektiv"]

# Föreslå saknade
saknade = vo_analyzer.suggest_missing_perspectives(
    text=text,
    behandlade_perspektiv=behandlade,
    alla_perspektiv=alla_perspektiv
)

for perspektiv in saknade:
    print(f"Perspektiv: {perspektiv['perspektiv']}")
    print(f"Anledning: {perspektiv['anledning']}")
    print(f"Relevans: {perspektiv['relevans']}\n")
```

---

## Installation och användning

### 1. Kör databasmigrering

```bash
psql -U postgres -d remissanalys -f database/migrations/002_add_verksamhetsomraden.sql
```

### 2. Seed databasen

```bash
cd remissanalys
python scripts/seed_database.py
```

### 3. Verifiera installation

```python
from app.models.database import Verksamhetsområde, PerspektivKatalog
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

engine = create_engine(settings.DATABASE_URL)
Session = sessionmaker(bind=engine)
session = Session()

# Kontrollera verksamhetsområden
print(f"Antal verksamhetsområden: {session.query(Verksamhetsområde).count()}")

# Kontrollera perspektiv
print(f"Antal perspektiv: {session.query(PerspektivKatalog).count()}")
```

---

## Förväntade resultat

### Förbättringar:

1. **Bättre relevansgradering**: LLM får kontext om verksamhetsområden → mer träffsäker bedömning av om frånvarande perspektiv borde behandlats

2. **Automatisk kategorisering**: Yttranden kopplas automatiskt till relevanta verksamhetsområden baserat på nyckelordsanalys

3. **Identifiering av luckor**: Systemet kan föreslå perspektiv som borde ha behandlats men saknas

4. **Ökad spårbarhet**: Varje yttrande dokumenteras med:
   - Vilka verksamhetsområden det berör
   - Relevans till strategiska prioriteringar
   - Automatisk vs manuell kategorisering

5. **Kontextuell analys**: Perspektivanalys sker med förståelse för Länsstyrelsens uppdrag och prioriteringar

---

## Nästa steg

### Kort sikt:
- [ ] Testa verksamhetsområdesanalys på historiska yttranden
- [ ] Kalibrera tröskelvärden för nyckelordsmatchning
- [ ] Validera föreslagna saknade perspektiv mot guldstandard

### Medellång sikt:
- [ ] Skapa API-endpoints för verksamhetsområdesanalys
- [ ] Implementera UI för att visa verksamhetsområden och strategiska prioriteringar
- [ ] Automatisk kategorisering vid uppladdning av nya yttranden

### Lång sikt:
- [ ] Maskininlärning för förbättrad kategorisering över tid
- [ ] Trend-analys: vilka verksamhetsområden förekommer oftast?
- [ ] Integration med diariesystem för automatisk hämtning av remisser

---

## Kontakt

**Projektägare:** Länsstyrelsen Västra Götaland
**Version:** 2.0
**Datum:** 2025-11-30
**Baserat på:** Årsredovisning 2024, Länsstyrelsen Västra Götalands län
