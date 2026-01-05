# Bidragsriktlinjer

## Utvecklingsmiljö

Se `INSTALLATION.md` för setup-instruktioner.

## Kodstandarder

### Python
- **Style:** PEP 8
- **Formatering:** Black (line length 100)
- **Linting:** Flake8
- **Type hints:** Använd MyPy

```bash
# Formatera kod
black backend/app

# Lint
flake8 backend/app

# Type check
mypy backend/app
```

### Git Workflow

1. Skapa en feature branch från `main`:
   ```bash
   git checkout -b feature/beskrivning
   ```

2. Commit med tydliga meddelanden:
   ```bash
   git commit -m "Add: Perspektivanalys för miljöpåverkan"
   ```

3. Push och skapa pull request

### Commit Messages

Format: `<Type>: <Beskrivning>`

**Typer:**
- `Add:` Ny funktionalitet
- `Fix:` Buggfix
- `Update:` Förbättring av befintlig funktion
- `Refactor:` Kodrefaktorering
- `Docs:` Dokumentation
- `Test:` Tester
- `Style:` Kodformatering

**Exempel:**
```
Add: LLM-analys av barnperspektiv
Fix: PDF-extraktion för skannade dokument
Update: Förbättrad prompt för juridiska aspekter
Docs: API-dokumentation för analyser-endpoint
```

## Testning

### Kör tester
```bash
cd backend
pytest tests/
```

### Skapa tester
- Enhetstest för all business logic
- Integrationstester för API-endpoints
- Minst 80% kodtäckning

```python
# Exempel: test_pdf_processor.py
def test_extract_text_from_pdf():
    processor = PDFProcessor()
    result = processor.extract_text(Path("test.pdf"))
    assert result["text"]
    assert result["pdf_hash"]
```

## Dokumentation

- Docstrings för alla funktioner och klasser
- Uppdatera API-dokumentation vid ändringar
- README för nya moduler

```python
def analyze_perspective(text: str, perspektiv: str) -> Dict:
    """
    Analysera ett perspektiv i yttrande-text.

    Args:
        text: Yttrande-text att analysera
        perspektiv: Namn på perspektivet

    Returns:
        Dict med analysresultat (närvaro, konfidens, textbelägg)

    Raises:
        ValueError: Om perspektiv inte finns i katalogen
    """
```

## Pull Request Process

1. Uppdatera dokumentation
2. Lägg till tester
3. Kör alla tester lokalt
4. Formatera kod med Black
5. Skapa PR med beskrivning
6. Vänta på code review
7. Åtgärda feedback
8. Merge när godkänd

## Code Review Checklist

- [ ] Kod följer PEP 8
- [ ] Tester finns och passerar
- [ ] Dokumentation uppdaterad
- [ ] Inga säkerhetsproblem
- [ ] Prestanda godtagbar
- [ ] Error handling implementerad
- [ ] Logging tillagt där relevant

## Projektstruktur

```
backend/app/
├── api/         # API endpoints (FastAPI routes)
├── core/        # Konfiguration, databas
├── models/      # SQLAlchemy models
├── services/    # Business logic
└── utils/       # Hjälpfunktioner
```

**Principer:**
- Services innehåller all business logic
- Models är endast databas-mappning
- API-endpoints är tunna, delegerar till services
- Utils är stateless hjälpfunktioner

## Frågor?

Kontakta projektledare eller öppna en issue.
