# Användarguide - Remissanalys

## Översikt

Detta system hjälper dig att:
1. Ladda upp och bearbeta remissyttranden (PDF)
2. Automatiskt analysera vilka perspektiv som behandlas
3. Jämföra yttranden över tid
4. Säkerställa konsistens i remissarbetet

## Komma igång

### 1. Ladda upp ett remissyttrande

Via webb-gränssnittet:
1. Klicka på "Nytt yttrande"
2. Ladda upp PDF-fil
3. Fyll i metadata:
   - Diarienummer
   - SOU-nummer
   - Yttrande-datum
   - Handläggare
4. Klicka "Ladda upp"

Systemet kommer automatiskt:
- Extrahera text från PDF
- Identifiera metadata
- Beräkna hash för duplettkontroll
- Extrahera tabeller och bilagor

### 2. Analysera perspektiv

Efter uppladdning kan du välja:

**Alternativ A: Automatisk analys (rekommenderat)**
- Systemet analyserar alla 4 primära perspektiv automatiskt
- Sekundära perspektiv analyseras om de är relevanta

**Alternativ B: Manuell analys**
- Välj specifika perspektiv att analysera
- Klicka "Analysera valda perspektiv"

Analysen tar ca 30-60 sekunder per perspektiv.

### 3. Granska resultat

Analysresultaten visar:

**För varje perspektiv:**
- **Närvaro:** Explicit / Implicit / Frånvarande
- **Konfidens:** Hög / Medel / Låg
- **Textbelägg:** Citat från yttrandet som stödjer bedömningen
- **Relevansgrad:** (endast för frånvarande perspektiv)

**Färgkoder:**
- 🟢 Grön = Explicit närvarande
- 🟡 Gul = Implicit närvarande
- 🔴 Röd = Frånvarande men relevant
- ⚪ Vit = Frånvarande och ej relevant

### 4. Validera och korrigera

Du kan:
1. Granska AI-bedömningen
2. Bekräfta eller korrigera
3. Lägga till kommentarer
4. Markera som validerad

Validerade analyser används för att förbättra systemets noggrannhet.

## Vanliga arbetsflöden

### Arbetsflöde 1: Nytt remissyttrande
```
1. Ladda upp PDF
2. Verifiera metadata
3. Kör automatisk analys
4. Granska resultat
5. Validera perspektiv
6. Exportera rapport
```

### Arbetsflöde 2: Jämföra med tidigare yttranden
```
1. Öppna yttrandet
2. Klicka "Jämför med liknande"
3. Systemet hittar tidigare yttranden på samma SOU/ämnesområde
4. Granska skillnader i perspektivbehandling
5. Exportera jämförelse
```

### Arbetsflöde 3: Kvalitetssäkring
```
1. Gå till "Guldstandard"
2. Välj yttranden för manuell genomgång
3. Bedöm perspektiv manuellt
4. Jämför med AI-bedömning
5. Dokumentera avvikelser
```

## Perspektivdefinitioner

### Primära perspektiv (analyseras alltid)

**1. Regional utveckling**
- Regional tillväxt
- Näringslivsutveckling
- Infrastruktur
- Regionala skillnader

**2. Juridiska aspekter**
- Rättslig grund
- Kompetensfördelning
- Förhållande till befintlig lagstiftning
- Tillämpbarhet

**3. Civilt försvar**
- Krishantering
- Beredskap
- Resiliens
- Totalförsvar

**4. Demokrati**
- Demokratiska processer
- Medborgerligt inflytande
- Transparens
- Rättssäkerhet

### Sekundära perspektiv (kontextberoende)

- Miljöpåverkan
- Barnperspektiv
- Jämställdhet
- Integration
- Kulturmiljö
- Folkhälsa
- Tillgänglighet
- Landsbygdsutveckling

## Tips och tricks

### För bästa resultat:
1. **Högkvalitativa PDFer:** Skannade dokument fungerar, men text-PDFer ger bättre resultat
2. **Tydlig metadata:** Fyll i korrekta uppgifter för bättre spårbarhet
3. **Validera regelbundet:** Hjälper systemet att lära och förbättra noggrannheten
4. **Använd guldstandard:** Skapa manuella bedömningar för komplexa yttranden

### Vanliga problem:

**Problem:** OCR misslyckades
**Lösning:** Kontrollera att Tesseract är installerat och PDFen är läsbar

**Problem:** Analys tar lång tid
**Lösning:** Stora yttranden (>20 sidor) kan ta flera minuter

**Problem:** Låg konfidens i bedömning
**Lösning:** Granska manuellt och validera - detta hjälper systemet

## Exportfunktioner

### Exportera enskilt yttrande
- PDF-rapport med alla analyser
- Excel-sammanfattning
- JSON-data för vidare bearbetning

### Exportera statistik
- Trendrapporter över tid
- Jämförelser mellan ämnesområden
- Kvalitetsmått

## Support

**Tekniska problem:**
- Kontakta IT-support

**Frågor om perspektiv:**
- Kontakta projektledare

**Förslag och feedback:**
- Använd feedbackfunktionen i systemet
