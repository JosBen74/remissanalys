# Snabbstart - Version 2.0 med Verksamhetsområdesanalys

## Förutsättningar

Du har redan:
- ✓ Installerat backend och databas
- ✓ Konfigurerat miljövariabler i `.env`
- ✓ Kört ursprungligt databasschema

## Installation av Version 2.0

### Steg 1: Kör ny databasmigrering

```bash
cd C:/Users/josef/remissanalys
psql -U postgres -d remissanalys -f database/migrations/002_add_verksamhetsomraden.sql
```

**Förväntat resultat:**
```
CREATE TABLE
CREATE TABLE
CREATE TABLE
CREATE TABLE
CREATE TABLE
CREATE INDEX
...
✓ Migration klar
```

### Steg 2: Seed databasen med ny data

```bash
python scripts/seed_database.py
```

**Förväntat resultat:**
```
============================================================
SEED DATABAS - Remissanalys
============================================================

Seedar verksamhetsområden...
  + Lade till: Övrig förvaltning och trafikföreskrifter
  + Lade till: Livsmedelskontroll, djurskydd och veterinära frågor
  ...
✓ 10 verksamhetsområden seedade

Seedar strategiska prioriteringar...
  + Lade till: Grön omställning
  + Lade till: Civilt försvar
  + Lade till: Demokrati
✓ 3 strategiska prioriteringar seedade

Seedar perspektiv...
  + Lade till: Regional utveckling
  + Lade till: Energiförsörjning och elektrifiering
  ...
✓ 20 perspektiv seedade

Skapar kopplingar perspektiv <-> verksamhetsområden...
  + Kopplade 'Regional utveckling' till 'Regional tillväxt och infrastrukturplanering'
  ...
✓ Kopplingar skapade

============================================================
✓ SEEDING KLAR!
============================================================
```

### Steg 3: Verifiera installation

```bash
cd backend
python -c "
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.core.config import settings
from app.models.database import Verksamhetsområde, PerspektivKatalog, StrategiskPrioritering

engine = create_engine(settings.DATABASE_URL)
Session = sessionmaker(bind=engine)
session = Session()

print(f'Verksamhetsområden: {session.query(Verksamhetsområde).count()}')
print(f'Perspektiv: {session.query(PerspektivKatalog).count()}')
print(f'Strategiska prioriteringar: {session.query(StrategiskPrioritering).count()}')
"
```

**Förväntat resultat:**
```
Verksamhetsområden: 10
Perspektiv: 20
Strategiska prioriteringar: 3
```

---

## Användning

### Exempel 1: Analysera verksamhetsområden i text

```python
from app.services.verksamhetsomrade_analyzer import VerksamhetsomradeAnalyzer

# Skapa analyzer
analyzer = VerksamhetsomradeAnalyzer()

# Exempeltext från ett yttrande
text = """
Länsstyrelsen tillstyrker förslaget om utbyggnad av vindkraft i Västerhavet.
Utbyggnaden är kritisk för att möta det ökande elbehovet och uppnå klimatmålen.
Vi ser positivt på att förslaget beaktar vattenmiljöaspekter och miljöprövning.
"""

# Analysera
resultat = analyzer.analyze_text(text)

# Visa resultat
for område in resultat["verksamhetsområden"]:
    print(f"\n{område['namn']}")
    print(f"  Relevans: {område['relevans']}")
    print(f"  Score: {område['score']}")
    print(f"  Matchade nyckelord:")
    for kw in område["matchade_nyckelord"]:
        print(f"    - {kw['nyckelord']} ({kw['förekomster']}x, {kw['prioritet']})")
```

**Förväntat resultat:**
```
Energi och klimat
  Relevans: Hög
  Score: 45
  Matchade nyckelord:
    - vindkraft (1x, högprioritet)
    - elnät (1x, högprioritet)
    - klimatmål (1x, högprioritet)

Naturvård och miljöskydd
  Relevans: Medelhög
  Score: 15
  Matchade nyckelord:
    - miljömål (1x, högprioritet)
    - vattenmiljö (1x, medel)
```

### Exempel 2: Analysera perspektiv med verksamhetsområdeskontext

```python
from app.services.llm_analyzer import LLMAnalyzer
from app.services.verksamhetsomrade_analyzer import VerksamhetsomradeAnalyzer
import json

# Ladda perspektiv
with open("backend/app/data/perspektiv_katalog_utokad.json", "r", encoding="utf-8") as f:
    perspektiv_data = json.load(f)

# Hitta perspektivet "Energiförsörjning och elektrifiering"
energi_perspektiv = next(p for p in perspektiv_data["perspektiv"]
                         if p["perspektiv_namn"] == "Energiförsörjning och elektrifiering")

# Analysera verksamhetsområden först
vo_analyzer = VerksamhetsomradeAnalyzer()
vo_resultat = vo_analyzer.analyze_text(text)

# Hämta relevanta områden och prioriteringar
relevanta_områden = [v["namn"] for v in vo_resultat["verksamhetsområden"][:3]]
strategiska_prio = [p["namn"] for p in vo_resultat["strategiska_prioriteringar"]]

# Analysera perspektiv med kontext
llm_analyzer = LLMAnalyzer()
perspektiv_resultat = llm_analyzer.analyze_perspective(
    text=text,
    perspektiv_namn=energi_perspektiv["perspektiv_namn"],
    perspektiv_beskrivning=energi_perspektiv["beskrivning"],
    indikatorer=energi_perspektiv["indikatorer"],
    verksamhetsområden=relevanta_områden,
    strategiska_prioriteringar=strategiska_prio
)

print(f"Närvaro: {perspektiv_resultat['närvaro']}")
print(f"Konfidens: {perspektiv_resultat['konfidens']}")
print(f"Textbelägg: {perspektiv_resultat['textbelägg']}")
print(f"Koppling till verksamhetsområde: {perspektiv_resultat.get('koppling_till_verksamhetsområde')}")
```

### Exempel 3: Föreslå saknade perspektiv

```python
# Lista behandlade perspektiv
behandlade_perspektiv = ["Regional utveckling", "Juridiska aspekter"]

# Ladda alla perspektiv
with open("backend/app/data/perspektiv_katalog_utokad.json", "r", encoding="utf-8") as f:
    alla_perspektiv = json.load(f)["perspektiv"]

# Föreslå saknade
saknade = vo_analyzer.suggest_missing_perspectives(
    text=text,
    behandlade_perspektiv=behandlade_perspektiv,
    alla_perspektiv=alla_perspektiv
)

print("\nSaknade perspektiv som borde behandlats:")
for perspektiv in saknade:
    print(f"\n- {perspektiv['perspektiv']}")
    print(f"  Anledning: {perspektiv['anledning']}")
    print(f"  Relevans: {perspektiv['relevans']}")
```

**Förväntat resultat:**
```
Saknade perspektiv som borde behandlats:

- Civilt försvar
  Anledning: Primärt perspektiv - bör alltid behandlas
  Relevans: Hög

- Demokrati
  Anledning: Primärt perspektiv - bör alltid behandlas
  Relevans: Hög

- Energiförsörjning och elektrifiering
  Anledning: Relevant för verksamhetsområde: Energi och klimat
  Relevans: Medel
```

---

## Konfiguration

Redigera `backend/app/core/config.py` eller `.env` för att anpassa:

```python
# Verksamhetsområdesanalys
ENABLE_VERKSAMHETSOMRADE_ANALYSIS=true  # Aktivera/inaktivera
KEYWORD_MATCH_THRESHOLD=10              # Minsta poäng för relevans
AUTO_IDENTIFY_VERKSAMHETSOMRADEN=true   # Automatisk identifiering

# Perspektivanalys
ENABLE_ENHANCED_RELEVANCE=true          # Förbättrad relevansgrad
SUGGEST_MISSING_PERSPECTIVES=true       # Föreslå saknade perspektiv
```

---

## Felsökning

### Problem: "Inga verksamhetsområden seedade"

**Lösning:**
```bash
# Kontrollera att JSON-filerna finns
ls backend/app/data/

# Förväntat:
# perspektiv_katalog_utokad.json
# verksamhetsomraden_seed.json
```

### Problem: "Kan inte importera VerksamhetsomradeAnalyzer"

**Lösning:**
```bash
# Kontrollera att filen finns
ls backend/app/services/verksamhetsomrade_analyzer.py

# Om saknas, kopiera från uppdateringspaket
```

### Problem: "Migration redan körd"

Inget problem! Migrationen är idempotent (kan köras flera gånger utan att orsaka fel).

---

## Nästa steg

1. **Testa på riktiga yttranden:**
   ```bash
   # Ladda upp PDF och analysera
   python scripts/analyze_yttrande.py path/to/yttrande.pdf
   ```

2. **Kalibrera tröskelvärden:**
   - Justera `KEYWORD_MATCH_THRESHOLD` i config
   - Testa olika värden: 5, 10, 15, 20

3. **Validera mot guldstandard:**
   - Kör analyser på guldstandard-korpus
   - Jämför automatisk kategorisering med manuell

4. **Skapa API-endpoints:**
   - Se `backend/app/api/routes/` för exempel
   - Lägg till endpoints för verksamhetsområdesanalys

---

## Support

Se fullständig dokumentation i:
- `docs/UPPDATERINGAR_2025-11-30.md` - Detaljerad beskrivning av uppdateringar
- `docs/projektspecifikation_remissanalys.md` - Ursprunglig specifikation
- `README.md` - Projektöversikt

**Projektägare:** Länsstyrelsen Västra Götaland
**Version:** 2.0
**Datum:** 2025-11-30
