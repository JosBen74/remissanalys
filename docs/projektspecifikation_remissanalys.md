# Projektspecifikation: AI-analys av remissyttranden

**Länsstyrelsen Västra Götaland**  
Version: 1.1  
Datum: 2025-11-29

---

## Innehållsförteckning

1. [Syfte och mål](#syfte-och-mål)
2. [Datamodell och arkitektur](#datamodell-och-arkitektur)
3. [Perspektivkatalog](#perspektivkatalog)
4. [LLM-strategi och prompt-design](#llm-strategi-och-prompt-design)
5. [Kvalitetssäkring och validering](#kvalitetssäkring-och-validering)
6. [Teknisk implementation](#teknisk-implementation)
7. [Riskhantering](#riskhantering)
8. [Implementationsplan](#implementationsplan)

---

## Syfte och mål

### Bakgrund

Länsstyrelsen Västra Götaland lämnar årligen yttranden på ett stort antal statliga utredningar (SOU) och propositioner. Historiska yttranden innehåller värdefull kunskap om olika perspektiv och ställningstaganden som kan återanvändas och systematiseras.

### Övergripande syfte

Skapa ett AI-baserat system för att:
- Extrahera och strukturera metadata från tidigare remissyttranden
- Identifiera och analysera vilka perspektiv som behandlas i varje yttrande
- Möjliggöra kunskapsåtervinning och jämförande analys
- Säkerställa konsistens i remissarbetet

### Konkreta mål

1. Digitalisera och strukturera minst 200 tidigare remissyttranden (2015–2024)
2. Uppnå minst 85% precision i perspektividentifiering (validerat mot guldstandard)
3. Reducera tid för bakgrundsforskning inför nya remisser med 40%
4. Skapa sökbart kunskapsbibliotek tillgängligt för remissgruppen

---

## Datamodell och arkitektur

### Entiteter och relationer

```
┌─────────────────┐
│ SOU_utredning   │
├─────────────────┤
│ id              │◄──┐
│ sou_nummer      │   │
│ titel           │   │ 1
│ utredningsår    │   │
│ departement     │   │
│ ämnesområde     │   │
└─────────────────┘   │
                      │
                      │ n
┌─────────────────────┐│
│ Remissyttrande      ││
├─────────────────────┤│
│ id                  ├┘
│ sou_id (FK)         │
│ diarienummer        │◄──┐
│ yttrande_datum      │   │
│ handläggare         │   │ 1
│ råtext_sökväg       │   │
│ extraherad_text     │   │
│ pdf_hash            │   │
│ version             │   │
└─────────────────────┘   │
                          │
                          │ n
┌─────────────────────────┐│
│ Perspektiv_analys       ││
├─────────────────────────┤│
│ id                      ├┘
│ yttrande_id (FK)        │
│ perspektiv_id (FK)      │──┐
│ närvaro                 │  │
│ konfidens               │  │
│ textbelägg              │  │
│ relevansgrad            │  │
│ analysversion           │  │
│ analyserad_datum        │  │
└─────────────────────────┘  │
                             │
                             │ n
                             │
                             │ 1
┌─────────────────────────┐  │
│ Perspektiv_katalog      │  │
├─────────────────────────┤  │
│ id                      │◄─┘
│ perspektiv_namn         │
│ kategori                │
│ beskrivning             │
│ indikatorer             │
│ version                 │
│ aktiv_från              │
└─────────────────────────┘
```

### Databasschema (SQL)

```sql
-- SOU-utredningar
CREATE TABLE sou_utredning (
    id INTEGER PRIMARY KEY,
    sou_nummer VARCHAR(50) UNIQUE NOT NULL,
    titel TEXT NOT NULL,
    utredningsår INTEGER,
    departement VARCHAR(100),
    ämnesområde VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Remissyttranden
CREATE TABLE remissyttrande (
    id INTEGER PRIMARY KEY,
    sou_id INTEGER REFERENCES sou_utredning(id),
    diarienummer VARCHAR(50) UNIQUE NOT NULL,
    yttrande_datum DATE,
    handläggare VARCHAR(100),
    råtext_sökväg VARCHAR(500),
    extraherad_text TEXT,
    pdf_hash VARCHAR(64),
    version INTEGER DEFAULT 1,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Perspektivkatalog
CREATE TABLE perspektiv_katalog (
    id INTEGER PRIMARY KEY,
    perspektiv_namn VARCHAR(100) NOT NULL,
    kategori VARCHAR(50), -- 'primär' eller 'sekundär'
    beskrivning TEXT,
    indikatorer TEXT, -- JSON-array med indikatorer
    version VARCHAR(10),
    aktiv_från DATE,
    aktiv_till DATE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Perspektivanalyser
CREATE TABLE perspektiv_analys (
    id INTEGER PRIMARY KEY,
    yttrande_id INTEGER REFERENCES remissyttrande(id),
    perspektiv_id INTEGER REFERENCES perspektiv_katalog(id),
    närvaro VARCHAR(20), -- 'Explicit', 'Implicit', 'Frånvarande'
    konfidens VARCHAR(20), -- 'Hög', 'Medel', 'Låg'
    textbelägg TEXT,
    relevansgrad INTEGER CHECK (relevansgrad BETWEEN 1 AND 3),
    analysversion VARCHAR(20),
    llm_modell VARCHAR(50),
    analyserad_datum TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    validerad BOOLEAN DEFAULT FALSE,
    validerad_av VARCHAR(100),
    validerad_datum TIMESTAMP
);

-- Index för prestanda
CREATE INDEX idx_yttrande_sou ON remissyttrande(sou_id);
CREATE INDEX idx_analys_yttrande ON perspektiv_analys(yttrande_id);
CREATE INDEX idx_analys_perspektiv ON perspektiv_analys(perspektiv_id);
CREATE INDEX idx_yttrande_datum ON remissyttrande(yttrande_datum);
```

### Separation av rådata och analysresultat

**Princip:** Bevara alltid källdata separat från analyserade data för att möjliggöra omanalys och spårbarhet.

- **Rådata:** PDF-filer lagras i filsystem med hash-kontroll
- **Extraherad text:** Lagras i databas men markeras som "rådata"
- **Analysresultat:** Separata tabeller med versionshantering och tidsstämplar

---

## Perspektivkatalog

### Primära perspektiv (alltid relevanta)

#### Regional utveckling
Bedömning av hur förslaget påverkar regional tillväxt, näringslivsutveckling, infrastruktur och utjämning av regionala skillnader inom länet.

**Indikatorer:**
- Koppling till regionala utvecklingsplaner
- Påverkan på arbetsmarknad och kompetensförsörjning
- Infrastrukturkonsekvenser
- Demografiska effekter

---

#### Juridiska aspekter
Analys av rättslig grund, kompetensfördelning mellan myndigheter, förhållande till befintlig lagstiftning och juridisk tillämpbarhet.

**Indikatorer:**
- Författningsenlighet
- Kompetensfördelning stat-region-kommun
- Tillämpningsproblem
- Behov av kompletterande författningsändringar

---

#### Civilt försvar
Bedömning av förslagets konsekvenser för samhällets krishantering, beredskap och resiliens enligt totalförsvarsperspektiv.

**Indikatorer:**
- Påverkan på kritisk infrastruktur
- Beredskapsaspekter
- Sårbarhetsanalys
- Koppling till totalförsvaret

---

#### Demokrati
Analys av påverkan på demokratiska processer, medborgerligt inflytande, transparens och rättssäkerhet.

**Indikatorer:**
- Medborgarinflytande och delaktighet
- Transparens i beslutsprocesser
- Rättssäkerhet
- Maktfördelning

---

### Sekundära perspektiv (kontextberoende)

#### Miljöpåverkan
Bedömning av direkta och indirekta miljöeffekter enligt miljömålssystemet.

**Indikatorer:**
- Klimatpåverkan
- Biologisk mångfald
- Resurshushållning
- Miljökvalitetsnormer

---

#### Barnperspektiv
Analys enligt FN:s barnkonvention – barnets bästa som utgångspunkt.

**Indikatorer:**
- Direkta effekter för barn
- Barnets rätt att komma till tals
- Långsiktig påverkan på barnets utveckling
- Likabehandling av barn

---

#### Jämställdhet
Bedömning av könsperspektivet och jämställdhetseffekter.

**Indikatorer:**
- Fördelning av resurser mellan könen
- Påverkan på makt och inflytande
- Könsstereotyper
- Intersektionalitet

---

#### Integration
Analys av påverkan på integration, mångfald och inkludering i samhället.

**Indikatorer:**
- Tillgänglighet för nyanlända
- Inkludering av minoritetsgrupper
- Språklig tillgänglighet
- Kulturell mångfald

---

#### Kulturmiljö
Bedömning av konsekvenser för kulturarv, bebyggelse och historiska värden.

**Indikatorer:**
- Påverkan på skyddade byggnader/miljöer
- Kulturhistoriska värden
- Traditionella näringar
- Immateriellt kulturarv

---

#### Folkhälsa
Analys av hälsoeffekter på befolkningen.

**Indikatorer:**
- Fysisk och psykisk hälsa
- Levnadsvanor
- Hälsoklyftor
- Tillgång till vård

---

#### Tillgänglighet
Bedömning av funktionshindersperspektiv och universell utformning.

**Indikatorer:**
- Fysisk tillgänglighet
- Digital tillgänglighet
- Kognitiv tillgänglighet
- Likvärdighet

---

#### Landsbygdsutveckling
Analys av specifika konsekvenser för landsbygd och glesbygd.

**Indikatorer:**
- Service och infrastruktur
- Näringslivsmöjligheter
- Befolkningsutveckling
- Digital infrastruktur

---

### Användningslogik för perspektiv

1. **Primära perspektiv** tillämpas alltid, oavsett utredningsämne
2. **Sekundära perspektiv** aktiveras baserat på:
   - Utredningens ämnesområde
   - Explicita direktiv i remissen
   - Länsstyrelsens särskilda ansvar/expertis

3. **Bedömningsskala per perspektiv:**
   - **Närvaro:** Explicit / Implicit / Frånvarande
   - **Konfidens:** Hög / Medel / Låg
   - **Textbelägg:** [exakt citat med sidnummer/styckenummer]
   - **Relevansgrad (om frånvarande):** 1 (låg) – 3 (hög)

---

## LLM-strategi och prompt-design

### Kedja av specialiserade prompts

Istället för en monolitisk prompt delas analysen upp i fyra steg:

#### Steg 1: Metadataextraktion

```
Uppgift: Extrahera följande metadata från remissyttrandet:
- SOU-nummer
- Utredningens titel
- Diarienummer
- Datum för yttrande
- Huvudsakligt ämnesområde (välj från lista)

Svara i JSON-format.
```

#### Steg 2: Perspektividentifiering (första genomgången)

```
Du är expert på att analysera myndigheters remissyttranden.

Givet remissyttrandet nedan, identifiera vilka av följande perspektiv som behandlas:

[Lista med perspektiv och indikatorer]

För varje perspektiv, ange:
- Närvaro: Explicit / Implicit / Frånvarande
- Konfidens: Hög / Medel / Låg
- Textbelägg: [exakt citat med sidnummer/styckenummer om tillgängligt]
- Om frånvarande: Relevansgrad (1-3) givet utredningens ämne

VIKTIGT: Ange endast "Explicit" om perspektivet uttryckligen diskuteras.
Ange "Implicit" endast om perspektivet är underförstått men ej direkt nämnt.
Vid tvivel, välj "Frånvarande" och bedöm relevansgrad istället.

Svara i JSON-format enligt följande struktur:
{
  "perspektiv_namn": {
    "närvaro": "Explicit|Implicit|Frånvarande",
    "konfidens": "Hög|Medel|Låg",
    "textbelägg": "...",
    "relevansgrad": 1-3 (endast om frånvarande)
  }
}
```

#### Steg 3: Validering och fördjupning

För perspektiv som identifierats med "Medel" eller "Låg" konfidens:

```
Du identifierade tidigare att perspektivet "[PERSPEKTIV]" förekommer [Explicit/Implicit] 
i remissyttrandet, men med [Medel/Låg] konfidens.

Granska detta perspektiv igen och:
1. Bekräfta eller ändra din bedömning av närvaro
2. Ange exakt vilka textavsnitt som stödjer din bedömning
3. Förklara kortfattat din tolkning

Om du ändrar bedömning, förklara varför.
```

#### Steg 4: Sammanfattning och flaggning

```
Baserat på perspektivanalysen, generera:
1. En kortfattad sammanfattning (max 3 meningar) av yttrandet
2. Lista de 3 mest centrala perspektiven
3. Flagga eventuella perspektiv som borde behandlats men saknas (relevansgrad 3)
```

### Few-shot-exempel

Inkludera 2–3 manuellt analyserade yttranden i prompten som referensexempel:

```
Exempel 1:
[Utdrag ur yttrande om skolpolitik]
→ Barnperspektiv: Explicit (Hög konfidens)
   Belägg: "Barnets bästa måste vara vägledande..." (s. 3, stycke 2)
→ Regional utveckling: Implicit (Medel konfidens)
   Belägg: Diskussion om lärartillgång relaterar till regional kompetensförsörjning
→ Miljöpåverkan: Frånvarande (Relevansgrad: 1)
```

---

## Kvalitetssäkring och validering

### Guldstandard-korpus

**Syfte:** Skapa referensmaterial för kalibrering och utvärdering av LLM-analys.

**Innehåll:**
- 10–15 manuellt analyserade yttranden
- Täcker variation i:
  - Ämnesområden (minst 5 olika)
  - Komplexitet (enkla/komplexa yttranden)
  - Längd (2–20 sidor)
  - Tidsperiod (2015–2024)

**Process:**
1. Två handläggare analyserar oberoende samma yttrande
2. Diskutera avvikelser och enas om slutgiltig bedömning
3. Dokumentera tolkningsgrunder för framtida referens

### Stratifierat valideringsurval

**Metod:** Validera proportionellt över kategorierna:

| Kategori                  | Andel av korpus | Antal att validera (vid 200 yttranden, 15% validering) |
|---------------------------|-----------------|---------------------------------------------------------|
| Miljö/klimat              | 25%             | 8 yttranden                                             |
| Regional utveckling       | 20%             | 6 yttranden                                             |
| Juridik/förvaltning       | 15%             | 5 yttranden                                             |
| Infrastruktur             | 15%             | 5 yttranden                                             |
| Social välfärd            | 15%             | 5 yttranden                                             |
| Övriga                    | 10%             | 3 yttranden                                             |

### Inter-rater reliability (IRR)

**Mätmetod:** Cohen's Kappa för överensstämmelse mellan:
1. Två mänskliga bedömare
2. LLM-analys vs. guldstandard

**Minimikrav:**
- Kappa > 0,70 för primära perspektiv
- Kappa > 0,60 för sekundära perspektiv

### Löpande kvalitetsmätning

**KPI:er:**

| Mätetal                           | Målvärde | Beräkning                                                    |
|-----------------------------------|----------|--------------------------------------------------------------|
| Precision (per perspektiv)        | > 85%    | True Positives / (True Positives + False Positives)         |
| Recall (per perspektiv)           | > 80%    | True Positives / (True Positives + False Negatives)         |
| F1-score (harmoniskt medel)       | > 0,82   | 2 × (Precision × Recall) / (Precision + Recall)             |
| Andel med hög konfidens           | > 70%    | Analyser med "Hög konfidens" / Totalt antal analyser        |
| Flaggade för manuell granskning   | < 20%    | Analyser med "Låg konfidens" / Totalt                        |

---

## Teknisk implementation

### Teknisk stack

**Backend:**
- Python 3.11+
- FastAPI (REST API)
- SQLAlchemy (ORM)
- PostgreSQL (databas)

**LLM-integration:**
- Anthropic Claude API (claude-sonnet-4-5-20250929)
- Fallback: OpenAI GPT-4
- Rate limiting och kostnadsövervakning

**PDF-bearbetning:**
- PyMuPDF (primär, snabb extraktion)
- pdfplumber (tabellextraktion)
- Tesseract OCR (för skannade dokument)

**Frontend:**
- React + TypeScript
- shadcn/ui komponentbibliotek
- TanStack Query (data fetching)

### Arkitekturskiss

```
┌──────────────┐
│   Frontend   │
│   (React)    │
└──────┬───────┘
       │ REST API
       │
┌──────▼────────────────────────┐
│     Backend (FastAPI)         │
├───────────────────────────────┤
│ - PDF-processor               │
│ - LLM-orchestrator            │
│ - Validerings-motor           │
│ - Export-modul                │
└──────┬───────────┬────────────┘
       │           │
       │           │
┌──────▼─────┐ ┌──▼──────────┐
│ PostgreSQL │ │ Filsystem   │
│ (metadata) │ │ (PDF-arkiv) │
└────────────┘ └─────────────┘
```

### PDF-bearbetningsprocess

```python
def process_pdf(pdf_path):
    """
    Steg 1: Grundläggande extraktion
    """
    # Läs PDF och extrahera text
    doc = fitz.open(pdf_path)
    text = ""
    for page in doc:
        text += page.get_text()
    
    # Beräkna hash för duplettkontroll
    pdf_hash = hashlib.sha256(Path(pdf_path).read_bytes()).hexdigest()
    
    """
    Steg 2: Kvalitetskontroll
    """
    # Detektera om PDF är skannad (behöver OCR)
    if is_scanned(doc):
        text = ocr_extract(pdf_path)
    
    # Bevara layout för tabeller
    tables = extract_tables(pdf_path)
    
    """
    Steg 3: Normalisering
    """
    # Ta bort sidhuvuden/sidfötter
    text = remove_headers_footers(text)
    
    # Normalisera whitespace
    text = normalize_whitespace(text)
    
    return {
        'text': text,
        'tables': tables,
        'hash': pdf_hash,
        'pages': len(doc)
    }
```

### LLM-orchestrator

```python
class RemissAnalyzer:
    def __init__(self, llm_client):
        self.llm = llm_client
        self.perspektiv_katalog = load_perspektiv()
    
    def analyze(self, yttrande_text):
        """Kedja av specialiserade analyser"""
        
        # Steg 1: Metadata
        metadata = self.extract_metadata(yttrande_text)
        
        # Steg 2: Perspektividentifiering
        perspektiv_analys = self.identify_perspektiv(
            yttrande_text, 
            self.perspektiv_katalog
        )
        
        # Steg 3: Validera osäkra bedömningar
        for perspektiv, bedömning in perspektiv_analys.items():
            if bedömning['konfidens'] in ['Medel', 'Låg']:
                perspektiv_analys[perspektiv] = self.validate_perspektiv(
                    yttrande_text,
                    perspektiv,
                    bedömning
                )
        
        # Steg 4: Sammanfattning
        sammanfattning = self.generate_summary(
            yttrande_text,
            perspektiv_analys
        )
        
        return {
            'metadata': metadata,
            'perspektiv': perspektiv_analys,
            'sammanfattning': sammanfattning,
            'timestamp': datetime.now(),
            'llm_version': self.llm.model
        }
```

### Hantering av bilagor

**Problem:** Remissyttranden innehåller ofta bilagor i separata filer.

**Lösning:**

1. **Mappningslogik:**
   - Filnamnskonvention: `[diarienummer]_bilaga[N].pdf`
   - Databaskoppling via `bilaga`-tabell

2. **Tabell för bilagor:**

```sql
CREATE TABLE bilaga (
    id INTEGER PRIMARY KEY,
    yttrande_id INTEGER REFERENCES remissyttrande(id),
    filnamn VARCHAR(500),
    bilagetyp VARCHAR(50), -- 'tabell', 'statistik', 'karta', etc.
    bearbetad BOOLEAN DEFAULT FALSE
);
```

---

## Riskhantering

### Identifierade risker och åtgärder

#### Risk 1: Hallucineringar i LLM-analys

**Sannolikhet:** Hög  
**Konsekvens:** Medel  
**Åtgärder:**
- Kräv alltid citatbelägg från källtext
- Flagga analyser utan textreferenser för manuell granskning
- Implementera automatisk kontroll: verifierar att citatet faktiskt finns i texten
- Undvik ledande frågor i prompts ("Finns perspektiv X?" → "Vilka perspektiv behandlas?")

#### Risk 2: Tolkningsglidning över tid

**Sannolikhet:** Medel  
**Konsekvens:** Hög  
**Åtgärder:**
- Versionshantera perspektivkatalogen med tydliga datum
- Dokumentera operationella definitioner för varje perspektiv
- Årlig översyn av perspektivdefinitioner
- Spara analysversion tillsammans med resultat för spårbarhet

#### Risk 3: Kontextförlust vid PDF-extraktion

**Sannolikhet:** Hög (för äldre/skannade dokument)  
**Konsekvens:** Hög  
**Åtgärder:**
- Använd OCR med layoutbevarande (pdfplumber, Tesseract)
- Manuell granskning av extraktionskvalitet för första batchen
- Flagga dokument med låg extraktionskvalitet
- Bevara alltid original-PDF för manuell åtkomst

#### Risk 4: Inconsekvent tillämpning av sekundära perspektiv

**Sannolikhet:** Medel  
**Konsekvens:** Medel  
**Åtgärder:**
- Tydliga regler för aktivering av sekundära perspektiv
- Koppla till utredningstyp/ämnesområde i databasen
- Dokumentera beslut om perspektivval per yttrande

#### Risk 5: Begränsad guldstandard-korpus

**Sannolikhet:** Medel  
**Konsekvens:** Hög  
**Åtgärder:**
- Prioritera mångfald över kvantitet (täck alla ämnesområden)
- Involvera flera handläggare i guldstandard-skapande
- Löpande utökning av guldstandard baserat på svåra fall

---

## Implementationsplan

### Fas 1: Förberedelse (Vecka 1–3)

**Mål:** Etablera grundläggande infrastruktur och referensmaterial

**Aktiviteter:**
- [ ] Sätt upp utvecklingsmiljö (PostgreSQL, Python, Git)
- [ ] Skapa databasschema enligt specifikation
- [ ] Samla in 50 representativa PDF-filer för testning
- [ ] Manuellt analysera 10–15 yttranden för guldstandard-korpus
- [ ] Dokumentera perspektivdefinitioner med exempel

**Leverabler:**
- Fungerande databasinstans
- Guldstandard-korpus (10–15 yttranden)
- Dokumenterad perspektivkatalog v1.1

---

### Fas 2: MVP – Metadataextraktion (Vecka 4–6)

**Mål:** Grundläggande PDF-bearbetning och metadataextraktion

**Aktiviteter:**
- [ ] Implementera PDF-extraktionsmodul
- [ ] Skapa prompt för metadataextraktion
- [ ] Testa på guldstandard-korpus
- [ ] Implementera kvalitetskontroll av extraherad text
- [ ] Bygg enkelt CLI för batch-processning

**Leverabler:**
- Fungerande PDF → Text-pipeline
- Metadata extraherat från 50 testdokument
- Utvärdering: precision >90% för SOU-nummer och diarienummer

---

### Fas 3: Perspektivanalys – Primära perspektiv (Vecka 7–10)

**Mål:** LLM-analys av 4 primära perspektiv

**Aktiviteter:**
- [ ] Implementera prompt-kedja för perspektivanalys
- [ ] Testa på guldstandard (endast primära perspektiv)
- [ ] Iterera prompts baserat på resultat
- [ ] Implementera tvåstegsvalidering för låg konfidens
- [ ] Mät IRR mot guldstandard

**Leverabler:**
- Fungerande perspektivanalys för primära perspektiv
- F1-score >0,80 på guldstandard
- Dokumenterad prompt-version v1.0

---

### Fas 4: Utökning till sekundära perspektiv (Vecka 11–13)

**Mål:** Inkludera alla 8 sekundära perspektiv

**Aktiviteter:**
- [ ] Utöka prompt med sekundära perspektiv
- [ ] Implementera kontextbaserad aktivering av perspektiv
- [ ] Testa på utökad guldstandard (20 yttranden)
- [ ] Mät precision/recall per perspektiv

**Leverabler:**
- Komplett perspektivanalys (12 perspektiv)
- Kategori-mappning SOU-typ → relevanta sekundära perspektiv

---

### Fas 5: Validering och skalning (Vecka 14–16)

**Mål:** Processera hela korpusen och validera kvalitet

**Aktiviteter:**
- [ ] Batch-processera 200 yttranden
- [ ] Stratifierad validering av 15% (30 yttranden)
- [ ] Justera prompts baserat på valideringsresultat
- [ ] Implementera automatisk flaggning av problematiska analyser
- [ ] Skapa rapport över kvalitetsmått

**Leverabler:**
- 200 analyserade yttranden i databas
- Valideringsrapport med KPI:er
- Lista över förbättringsområden

---

### Fas 6: Användargränssnitt och export (Vecka 17–20)

**Mål:** Gör systemet tillgängligt för slutanvändare

**Aktiviteter:**
- [ ] Bygg webbgränssnitt (React)
  - Sök efter SOU/ämnesområde/perspektiv
  - Visa yttranden med perspektivanalys
  - Jämför yttranden på samma SOU
- [ ] Implementera export till Excel/Word
- [ ] Skapa användardokumentation
- [ ] Användartest med 3–5 remisshandläggare

**Leverabler:**
- Fungerande webbapplikation
- Användardokumentation
- Feedback från användartest

---

### Fas 7: Driftsättning och överlämnande (Vecka 21–22)

**Mål:** Produktionssättning och kunskapsöverföring

**Aktiviteter:**
- [ ] Sätt upp produktionsmiljö
- [ ] Migrera data till produktion
- [ ] Utbilda remissgruppen (2 tillfällen)
- [ ] Dokumentera drift och underhåll
- [ ] Etablera process för löpande tillägg av nya yttranden

**Leverabler:**
- System i drift
- Utbildade användare
- Driftsdokumentation
- Plan för kontinuerlig förbättring

---

## Framtida utvecklingsmöjligheter

### Kort sikt (6 månader)

- Automatisk kategorisering av nya inkommande remisser
- Integration med diariesystem för automatisk hämtning
- Notifieringar när ny SOU publiceras inom relevant område

### Medellängd (1 år)

- Jämförande analys mot andra länsstyrelsers yttranden
- Tidsserie-analys: hur har perspektiv förändrats över tid?
- Prediktiv modell: "För denna typ av SOU bör följande perspektiv beaktas"

### Lång sikt (2+ år)

- Automatgenerering av utkast till remissyttranden baserat på historik
- Integration med kunskapsdatabas för automatisk faktagranskning
- Multi-myndighets-perspektiv: aggregera kunskap från flera myndigheter

---

## Bilagor

### Bilaga A: Exempelprompt (Perspektivanalys)

```
Du är expert på att analysera svenska myndigheters remissyttranden på statliga utredningar.

Din uppgift är att identifiera vilka perspektiv som behandlas i följande remissyttrande.

PERSPEKTIV ATT ANALYSERA:

Primära (alltid relevanta):
1. Regional utveckling
2. Juridiska aspekter
3. Civilt försvar
4. Demokrati

Sekundära (kontextberoende):
5. Miljöpåverkan
6. Barnperspektiv
7. Jämställdhet
8. Integration
9. Kulturmiljö
10. Folkhälsa
11. Tillgänglighet
12. Landsbygdsutveckling

För varje perspektiv, ange:
- Närvaro: Explicit / Implicit / Frånvarande
- Konfidens: Hög / Medel / Låg
- Textbelägg: [exakt citat med sidnummer om tillgängligt]
- Relevansgrad (endast om frånvarande): 1 (låg) – 3 (hög)

VIKTIGA RIKTLINJER:
- "Explicit" = perspektivet diskuteras uttryckligen i texten
- "Implicit" = perspektivet är underförstått men inte direkt nämnt
- "Frånvarande" = perspektivet behandlas inte alls
- Vid tvivel, välj "Frånvarande" och bedöm relevansgrad

Svara i följande JSON-format:
{
  "regional_utveckling": {
    "närvaro": "Explicit|Implicit|Frånvarande",
    "konfidens": "Hög|Medel|Låg",
    "textbelägg": "...",
    "relevansgrad": 1-3
  },
  [... för alla 12 perspektiv]
}

REMISSYTTRANDE ATT ANALYSERA:

[YTTRANDETEXT INFOGAS HÄR]
```

---

### Bilaga B: Versionshantering

| Dokumentversion | Datum      | Förändring                                                     | Författare |
|-----------------|------------|----------------------------------------------------------------|------------|
| 1.0             | 2025-11-29 | Ursprunglig specifikation                                      | [Namn]     |
| 1.1             | 2025-11-29 | Uppdaterad perspektivkatalog (borttaget "Ekonomiska konsekvenser", tillagt "Civilt försvar" och "Demokrati") | [Namn] |

---

**Dokumentägare:** Länsstyrelsen Västra Götaland, Avdelning för regional utveckling  
**Kontaktperson:** [Namn], [E-post]  
**Senast uppdaterad:** 2025-11-29
