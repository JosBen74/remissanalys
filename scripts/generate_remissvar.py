"""
Script för att automatiskt generera utkast till remissvar
Använder Anthropic Claude API och Länsstyrelsens 28-perspektivsmodell

Användning:
    python scripts/generate_remissvar.py --url "https://regeringen.se/..." --output "output.md"
    python scripts/generate_remissvar.py --pdf "path/to/sou.pdf" --output "output.md"
"""

import argparse
import json
import sys
from pathlib import Path
from datetime import date
from typing import Dict, List, Optional

# Lägg till backend till path
sys.path.insert(0, str(Path(__file__).parent.parent / "backend"))

import anthropic
from app.core.config import settings
from app.services.pdf_processor import PDFProcessor


def load_perspektiv_catalog(data_dir: Path) -> Dict:
    """Ladda perspektivkatalog"""
    with open(data_dir / "perspektiv_katalog_utokad.json", "r", encoding="utf-8") as f:
        return json.load(f)


def load_lardomar(data_dir: Path) -> str:
    """Ladda lärdomar för remissvar"""
    lardomar_path = data_dir / "lardomar_remissvar.md"
    if lardomar_path.exists():
        with open(lardomar_path, "r", encoding="utf-8") as f:
            return f.read()
    return ""


def fetch_sou_from_url(url: str) -> str:
    """Hämta SOU-text från URL (placeholder - implementera med WebFetch eller scraping)"""
    # TODO: Implementera med requests + BeautifulSoup eller WebFetch
    raise NotImplementedError("URL-hämtning inte implementerad ännu. Använd PDF istället.")


def extract_pdf_text(pdf_path: Path) -> str:
    """Extrahera text från PDF"""
    processor = PDFProcessor()
    result = processor.extract_text(pdf_path)
    return result["text"]


def build_remissvar_prompt(
    sou_text: str,
    perspektiv_data: Dict,
    lardomar: str,
    context: Optional[Dict] = None
) -> str:
    """Bygg prompt för remissvar-generering"""

    # Lägg till kontext om det finns
    kontext_text = ""
    if context:
        if context.get("erfarenheter"):
            kontext_text += f"\n**LÄNSSTYRELSENS ERFARENHETER ATT LYFTA FRAM:**\n"
            for erf in context["erfarenheter"]:
                kontext_text += f"- {erf}\n"

        if context.get("referenser"):
            kontext_text += f"\n**DOKUMENT ATT REFERERA TILL:**\n"
            for ref in context["referenser"]:
                kontext_text += f"- {ref}\n"

        if context.get("prioriterade_forslag"):
            kontext_text += f"\n**SÄRSKILT VIKTIGA FÖRSLAG ATT KOMMENTERA:**\n"
            for forslag in context["prioriterade_forslag"]:
                kontext_text += f"- {forslag}\n"

    prompt = f"""Du är en expert på att skriva remissvar för Länsstyrelsen Västra Götaland.

**UPPGIFT:**
Skapa ett utkast till remissvar på den bifogade SOU-utredningen. Använd Länsstyrelsens 28-perspektivsmodell och följ de dokumenterade lärdomarna.

**LÄNSSTYRELSENS KONTEXT:**
- Myndighet: Länsstyrelsen Västra Götaland
- Roll: Regeringens företrädare i länet, statlig förvaltning
- Strategiska prioriteringar: Grön omställning, Civilt försvar, Demokrati
- 10 verksamhetsområden enligt Årsredovisning 2024
- Särskild roll: Vattenmyndighet Västerhavet, civilområdesansvarig

**28 PERSPEKTIV ATT ANALYSERA:**

**PRIMÄRA (behandlas alltid):**
1. Regional utveckling
2. Juridiska aspekter
3. Civilt försvar
4. Demokrati

**SEKUNDÄRA (behandlas när relevant):**
5. Miljöpåverkan
6. Barnperspektiv
7. Jämställdhet
8. Integration
9. Kulturmiljö
10. Folkhälsa
11. Tillgänglighet
12. Landsbygdsutveckling
13. Energiförsörjning och elektrifiering
14. Infrastrukturutveckling
15. Vattenmiljö och vattenförvaltning
16. Livsmedelssäkerhet och djurskydd
17. Jordbruk och areella näringar
18. Bostadsförsörjning
19. Samhällsplanering och markanvändning
20. Viltförvaltning
21. Integritetsskydd
22. Personer med funktionsnedsättning
23. Korruption och intern kontroll
24. Digitaliseringsperspektiv
25. Effektivitet i staten
26. Utanförskap
27. Företagande och konkurrens
28. EU-rätten

**VIKTIGA LÄRDOMAR ATT FÖLJA:**

{lardomar[:2000]}  # Begränsad längd för prompt

**VIKTIGASTE PRINCIPER:**
1. **Konkret före teoretiskt** – ge exempel från Länsstyrelsens verksamhet
2. **Lösningsorienterat språk** – "möjliggörande lösningar" istället för hinder
3. **Balansera kritik** – för varje negativ, en positiv kommentar
4. **Namnge specifika projekt** – t.ex. "järnvägen Göteborg-Borås"
5. **Textförslag** – ge färdiga meningar för varje viktigt perspektiv

{kontext_text}

**STRUKTUR SOM SKA ANVÄNDAS:**

# UTKAST - Remissvar

**Länsstyrelsen Västra Götaland**

## Sammanfattning
[1 sida max: Välkomna, egna framgångar, huvudsakligt tillstyrkande, reservationer, vad som saknas]

## [NYA AVSNITT baserat på kontext]
[Om det finns specifika erfarenheter eller dokument att lyfta fram]

## Perspektivanalys enligt Länsstyrelsens ramverk

### PRIMÄRA PERSPEKTIV (behandlas alltid)

#### 1. Regional utveckling ⭐⭐⭐
**BEDÖMNING:** [Kort bedömning]
**SYNPUNKTER:**
- [Konkreta punkter]
**VÄSTSVENSKT PERSPEKTIV:**
- [Regional kontext]
**TEXTFÖRSLAG:**
> "[Färdig mening]"

[... fortsätt för alla 4 primära perspektiv ...]

### SEKUNDÄRA PERSPEKTIV (kontextberoende)

[Analysera alla 24 sekundära perspektiv och inkludera de som är relevanta]

## Sammanfattande bedömning per utredningskapitel
[Kort bedömning av huvudkapitlen]

## Länsstyrelsens samlade förslag
[Numrerad lista med konkreta förslag]

## Bakgrundsinformation
[Standard-text om Länsstyrelsen]

---

**SOU-TEXT ATT ANALYSERA:**

{sou_text[:50000]}  # Begränsa till ~50k tecken för att inte överskrida token-limit

---

**INSTRUKTIONER:**
1. Läs igenom SOU-texten noggrant
2. Identifiera vilka av de 28 perspektiven som är relevanta
3. För varje relevant perspektiv:
   - Ge en bedömning (⭐⭐⭐ system)
   - Identifiera konkreta synpunkter från Länsstyrelsens perspektiv
   - Föreslå lösningar, inte bara kritik
   - Ge ett färdigt TEXTFÖRSLAG
4. Skriv en balanserad sammanfattning
5. Lista konkreta förslag till slut

**TON:**
- Professionell men lösningsorienterad
- Balanserad: både tillstyrkande och kritik
- Konkret: använd exempel och siffror
- Konstruktiv: föreslå lösningar

**BÖRJA SKRIVA REMISSVARET NU:**
"""

    return prompt


def generate_remissvar(
    sou_text: str,
    output_path: Path,
    context: Optional[Dict] = None
) -> str:
    """Generera remissvar med Claude API"""

    # Ladda data
    data_dir = Path(__file__).parent.parent / "backend" / "app" / "data"
    perspektiv_data = load_perspektiv_catalog(data_dir)
    lardomar = load_lardomar(data_dir)

    # Bygg prompt
    prompt = build_remissvar_prompt(sou_text, perspektiv_data, lardomar, context)

    # Anropa Claude API
    print("🤖 Genererar remissvar med Claude...")
    print(f"   Perspektiv: {perspektiv_data['metadata']['antal_perspektiv']}")
    print(f"   Modell: {settings.ANTHROPIC_MODEL}")

    client = anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY)

    response = client.messages.create(
        model=settings.ANTHROPIC_MODEL,
        max_tokens=16000,  # Tillåt längre svar
        temperature=0.3,  # Lägre för mer konsistent output
        messages=[
            {"role": "user", "content": prompt}
        ]
    )

    remissvar_text = response.content[0].text

    # Spara resultat
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(remissvar_text)

    print(f"✅ Remissvar sparat till: {output_path}")
    print(f"   Längd: {len(remissvar_text)} tecken")

    # Analysera resultat
    antal_perspektiv = remissvar_text.count("###")
    print(f"   Antal perspektiv: ~{antal_perspektiv}")

    return remissvar_text


def main():
    """Huvudfunktion"""
    parser = argparse.ArgumentParser(
        description="Generera utkast till remissvar med AI"
    )

    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument(
        "--pdf",
        type=str,
        help="Sökväg till PDF med SOU-utredning"
    )
    group.add_argument(
        "--url",
        type=str,
        help="URL till SOU-utredning på regeringen.se"
    )

    parser.add_argument(
        "--output",
        type=str,
        required=True,
        help="Sökväg för output-fil (.md)"
    )

    parser.add_argument(
        "--context",
        type=str,
        help="JSON-fil med extra kontext (erfarenheter, referenser, etc.)"
    )

    args = parser.parse_args()

    # Hämta SOU-text
    print("📄 Hämtar SOU-text...")
    if args.pdf:
        pdf_path = Path(args.pdf)
        if not pdf_path.exists():
            print(f"❌ PDF-fil hittades inte: {pdf_path}")
            sys.exit(1)
        sou_text = extract_pdf_text(pdf_path)
        print(f"✅ Text extraherad från PDF: {len(sou_text)} tecken")
    else:
        sou_text = fetch_sou_from_url(args.url)

    # Ladda kontext om angiven
    context = None
    if args.context:
        with open(args.context, "r", encoding="utf-8") as f:
            context = json.load(f)
        print(f"✅ Kontext laddad från: {args.context}")

    # Generera remissvar
    output_path = Path(args.output)
    remissvar_text = generate_remissvar(sou_text, output_path, context)

    print("\n" + "="*60)
    print("✅ KLART! Remissvar genererat.")
    print("="*60)
    print(f"\n📝 Nästa steg:")
    print(f"   1. Granska utk astet: {output_path}")
    print(f"   2. Komplettera med:")
    print(f"      - Specifika exempel från verksamheten")
    print(f"      - Referenser till interna dokument")
    print(f"      - Siffror och kvantifieringar")
    print(f"   3. Validera med checklistan")
    print(f"   4. Låt handläggare granska")


if __name__ == "__main__":
    main()
