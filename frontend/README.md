# Remissanalys Frontend

AI-stödd gränssnitt för att generera remissvar enligt Länsstyrelsens 28-perspektivsmodell.

## Funktioner

- **PDF-uppladdning**: Ladda upp SOU-utredningar i PDF-format
- **Kontext-formulär**: Lägg till Länsstyrelsens erfarenheter, referenser och prioriteringar
- **AI-generering**: Använder Anthropic Claude för att skapa remissvar enligt 28-perspektivsmodellen
- **Validering**: Interaktiv checklista med ~150 kvalitetskontroller
- **Export**: Exportera som Markdown, text eller kopiera till urklipp

## Teknisk stack

- **React 18** med TypeScript
- **Vite** för snabb utveckling och build
- **Axios** för API-anrop
- **React Markdown** för förhandsgranskning
- **Lucide React** för ikoner

## Installation

### 1. Installera dependencies

```bash
npm install
```

### 2. Starta utvecklingsserver

```bash
npm run dev
```

Applikationen startar på `http://localhost:3000`

### 3. Backend måste köra

Säkerställ att backend körs på `http://localhost:8000`:

```bash
cd ../backend
uvicorn app.main:app --reload
```

## Byggning för produktion

```bash
npm run build
```

Byggda filer hamnar i `dist/`-mappen.

För att förhandsgranska produktionsbygget:

```bash
npm run preview
```

## Användning

### Steg 1: Ladda upp SOU
1. Dra och släpp en PDF-fil eller klicka för att välja
2. Vänta medan texten extraheras från PDF:en

### Steg 2: Lägg till kontext
1. Fyll i Länsstyrelsens erfarenheter
2. Lägg till referenser och dokument
3. Ange prioriterade förslag från utredningen
4. Lägg till regionala exempel

### Steg 3: Generera remissvar
1. Klicka på "Generera remissvar"
2. Vänta 30-60 sekunder medan AI:n analyserar enligt 28 perspektiv
3. Granska, redigera eller generera om vid behov

### Steg 4: Validera
1. Gå igenom checklistans ~150 punkter
2. Bocka av kvalitetskontroller
3. Se completeness-statistik

### Steg 5: Exportera
1. Kopiera till urklipp för Word
2. Ladda ner som Markdown (.md)
3. Ladda ner som text (.txt)

## API-endpoints

Frontenden kommunicerar med följande endpoints:

- `POST /api/remissvar/upload-pdf` - Ladda upp och extrahera PDF
- `POST /api/remissvar/generate` - Generera remissvar med AI
- `GET /api/remissvar/checklist` - Hämta valideringschecklista
- `POST /api/remissvar/validate` - Spara valideringsresultat
- `GET /api/remissvar/export/{id}` - Exportera remissvar
- `GET /api/remissvar/context-template` - Hämta kontext-mall

## Projektstruktur

```
frontend/
├── src/
│   ├── components/
│   │   ├── RemissvarGenerator.tsx    # Huvudkomponent med stepper
│   │   ├── PDFUpload.tsx              # PDF-uppladdning
│   │   ├── ContextForm.tsx            # Kontext-formulär
│   │   ├── RemissvarPreview.tsx       # Generering och förhandsgranskning
│   │   ├── ValidationChecklist.tsx    # Validering med checklista
│   │   └── ExportOptions.tsx          # Export-alternativ
│   ├── services/
│   │   └── api.ts                     # API-anrop
│   ├── types/
│   │   └── index.ts                   # TypeScript-typer
│   ├── App.tsx                        # Root-komponent
│   ├── main.tsx                       # Entry point
│   └── index.css                      # Global styling
├── index.html                         # HTML template
├── package.json                       # Dependencies
├── tsconfig.json                      # TypeScript config
└── vite.config.ts                     # Vite config
```

## Anpassning

### Färger

Färgschema definieras i `src/index.css`:

```css
:root {
  --primary: #003d5c;        /* Länsstyrelsens primärfärg */
  --primary-light: #005a87;
  --secondary: #4a7c59;
  --accent: #d4a253;
  /* ... */
}
```

### API-URL

Om backend körs på en annan port/host, uppdatera `vite.config.ts`:

```typescript
server: {
  port: 3000,
  proxy: {
    '/api': {
      target: 'http://localhost:8000',  // Ändra här
      changeOrigin: true,
    }
  }
}
```

## Felsökning

### Problem: API-anrop fungerar inte
- Kontrollera att backend körs på port 8000
- Kontrollera CORS-inställningar i backend
- Öppna DevTools (F12) och kolla Network-fliken

### Problem: PDF-uppladdning misslyckas
- Kontrollera att PDF:en inte är skadad
- Kontrollera att backend har PDF-processorer installerade (PyMuPDF, pdfplumber)
- Kontrollera backend-loggar för fel

### Problem: AI-generering timeout
- Claude API kan ta 30-60 sekunder
- Kontrollera att ANTHROPIC_API_KEY är korrekt i backend/.env
- Kontrollera backend-loggar

## Utveckling

### Linting

```bash
npm run lint
```

### TypeScript check

```bash
npx tsc --noEmit
```

## Licens

Internt projekt för Länsstyrelsen Västra Götaland.
