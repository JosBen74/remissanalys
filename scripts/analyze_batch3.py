"""
Analysera Batch3 exempel-remissvar och extrahera lärdomar
"""

import sys
from pathlib import Path

# Lägg till backend-katalogen i Python-sökvägen
backend_path = Path(__file__).parent.parent / "backend"
sys.path.insert(0, str(backend_path))

from app.services.docx_processor import DOCXProcessor
from app.core.config import settings
import anthropic
import os
from dotenv import load_dotenv

# Ladda miljövariabler
load_dotenv(backend_path / ".env")


def load_batch3_examples():
    """Ladda alla Batch3 exempel från DOCX-filer"""

    processor = DOCXProcessor()
    examples_dir = Path(__file__).parent.parent / "data" / "raw_pdfs" / "Batch3_exempel"

    examples = []
    docx_files = sorted(list(examples_dir.glob("*.docx")))

    print(f"\n🔍 Hittade {len(docx_files)} DOCX-filer i Batch3\n")

    for docx_path in docx_files:
        print(f"📄 Laddar: {docx_path.name}...")
        try:
            result = processor.extract_text(docx_path)

            examples.append({
                'filename': docx_path.name,
                'text': result['text'],
                'char_count': len(result['text']),
                'metadata': result.get('metadata', {})
            })

            print(f"   ✅ {len(result['text']):,} tecken extraherade")

        except Exception as e:
            print(f"   ❌ Fel: {e}")
            continue

    return examples


def analyze_with_ai(examples: list):
    """Använd Claude AI för att analysera exempel och extrahera lärdomar"""

    # Bygg prompt med alla exempel
    example_texts = []
    for i, ex in enumerate(examples, 1):
        # Begränsa till max 8000 tecken per exempel för att spara tokens
        text_preview = ex['text'][:8000]
        example_texts.append(f"""
### EXEMPEL {i}: {ex['filename']}
**Metadata:** {ex['metadata']}
**Längd:** {ex['char_count']:,} tecken

**TEXT:**
{text_preview}
{"..." if len(ex['text']) > 8000 else ""}
""")

    combined_examples = "\n\n---\n\n".join(example_texts)

    prompt = f"""Du är expert på att analysera remissvar från svenska myndigheter.

Analysera dessa {len(examples)} exempel-remissvar från Länsstyrelsen Västra Götaland och extrahera:

1. **GEMENSAMMA STRUKTURMÖNSTER**
   - Dokumentstruktur (sidhuvud/sidfot, rubriknivåer, standardtexter)
   - Hur börjar och avslutar remissvaren?
   - Vilka obligatoriska sektioner finns?

2. **SPRÅK OCH TON**
   - Återkommande fraser och formuleringar
   - Hur uttrycks stöd för förslag?
   - Hur uttrycks kritik eller reservationer?
   - Hur balanseras positiva och negativa kommentarer?

3. **INNEHÅLLSMÖNSTER**
   - Hur refereras till Länsstyrelsens egen verksamhet?
   - Hur refereras till lag och förordning?
   - Hur ges textförslag?
   - Hur uttrycks osäkerhet eller oklarheter?

4. **PERSPEKTIVANVÄNDNING**
   - Vilka perspektiv dominerar? (t.ex. rättssäkerhet, praktisk genomförbarhet, ekonomi)
   - Hur kopplas perspektiv ihop?
   - Vilka perspektiv-kombinationer förekommer?

5. **ARGUMENTATION**
   - Hur byggs argument upp?
   - Vilka typer av belägg används?
   - Hur används exempel från verksamheten?

6. **NYA INSIGHTS**
   - Vad är NYTT jämfört med tidigare analys (från Batch1 och Batch2)?
   - Finns det nya formuleringar?
   - Finns det nya mönster?
   - Finns det avvikelser från tidigare lärdomar?

**VIKTIGT:**
- Ge konkreta citat från texterna (minst 15-20 formuleringar)
- Notera varje mönster du ser upprepas
- Identifiera hierarkier (vad prioriteras?)
- Fokusera på vad som är NYTT eller ANNORLUNDA jämfört med tidigare batch

---

{combined_examples}

---

**BÖRJA ANALYSEN:**
"""

    print("\n🤖 Anropar Claude API för analys...")
    print(f"📊 Total promptlängd: {len(prompt):,} tecken\n")

    try:
        client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

        response = client.messages.create(
            model="claude-sonnet-4-5-20250929",
            max_tokens=16000,
            temperature=0.3,
            messages=[
                {"role": "user", "content": prompt}
            ]
        )

        analysis_text = response.content[0].text

        print(f"✅ Analys klar! ({len(analysis_text):,} tecken)\n")

        return analysis_text

    except Exception as e:
        print(f"❌ AI-analys misslyckades: {e}")
        return None


def save_analysis(analysis_text: str, output_path: Path):
    """Spara analysen till fil"""

    with open(output_path, "w", encoding="utf-8") as f:
        f.write(f"""# Analys av Batch3 Exempel-Remissvar
## Länsstyrelsen Västra Götaland

**Genererad:** {os.popen('date').read().strip()}
**AI-modell:** claude-sonnet-4-5-20250929

---

{analysis_text}

---

**NÄSTA STEG:**
1. Integrera dessa insights i `lardomar_remissvar.md`
2. Uppdatera `best_practices_checklista.md` om nya checkpunkter identifierats
3. Lägg till nya exempel-formuleringar i prompts
""")

    print(f"💾 Analys sparad till: {output_path}")


def main():
    """Huvudfunktion"""

    print("=" * 60)
    print("🔬 BATCH3 EXEMPEL-ANALYS")
    print("=" * 60)

    # 1. Ladda exempel
    examples = load_batch3_examples()

    if not examples:
        print("❌ Inga exempel kunde laddas!")
        return

    print(f"\n✅ {len(examples)} exempel laddade")
    print(f"📊 Total längd: {sum(ex['char_count'] for ex in examples):,} tecken\n")

    # 2. Analysera med AI
    analysis = analyze_with_ai(examples)

    if not analysis:
        print("❌ Analys misslyckades!")
        return

    # 3. Spara resultat
    output_path = Path(__file__).parent.parent / "backend" / "app" / "data" / "analys_batch3_exempel.md"
    save_analysis(analysis, output_path)

    print("\n" + "=" * 60)
    print("✅ KLART!")
    print("=" * 60)
    print(f"\n📄 Läs analysen: {output_path}")
    print("\nNästa steg:")
    print("  1. Granska analysen")
    print("  2. Integrera nya insights i lardomar_remissvar.md")
    print("  3. Uppdatera best_practices_checklista.md om behov\n")


if __name__ == "__main__":
    main()
