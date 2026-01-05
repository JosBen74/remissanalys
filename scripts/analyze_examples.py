"""
Analysera exempel-remissvar för att extrahera lärdomar och mönster
"""

import sys
from pathlib import Path
import json

# Lägg till backend till path
sys.path.insert(0, str(Path(__file__).parent.parent / "backend"))

from app.services.pdf_processor import PDFProcessor
import anthropic
from app.core.config import settings


def analyze_remissvar_examples(examples_dir: Path):
    """
    Analysera alla exempel-remissvar i en katalog

    Args:
        examples_dir: Katalog med exempel-PDF:er
    """

    processor = PDFProcessor()

    # Hitta alla PDF:er
    pdf_files = list(examples_dir.glob("*.pdf"))

    if not pdf_files:
        print(f"❌ Inga PDF:er hittades i {examples_dir}")
        return

    print(f"📄 Hittade {len(pdf_files)} exempel-remissvar")
    print("=" * 60)

    # Extrahera text från alla exempel
    examples = []
    for pdf_path in pdf_files:
        print(f"\n📖 Läser: {pdf_path.name}")
        try:
            result = processor.extract_text(pdf_path)
            text = result["text"]

            examples.append({
                "filename": pdf_path.name,
                "text": text,
                "char_count": len(text),
                "word_count": len(text.split()),
                "metadata": result.get("metadata", {})
            })

            print(f"   ✓ {len(text):,} tecken, {len(text.split()):,} ord")

        except Exception as e:
            print(f"   ❌ Fel: {e}")

    if not examples:
        print("❌ Kunde inte extrahera text från någon PDF")
        return

    print(f"\n✓ Extraherade text från {len(examples)} exempel")
    print("=" * 60)

    # Analysera med AI
    print("\n🤖 Analyserar exempel med Claude AI...")
    analyze_with_ai(examples)


def analyze_with_ai(examples: list):
    """Använd Claude AI för att analysera exempel och extrahera lärdomar"""

    # Kombinera alla exempel-texter
    combined_text = "\n\n--- NÄSTA EXEMPEL ---\n\n".join([
        f"EXEMPEL {i+1}: {ex['filename']}\n\n{ex['text'][:20000]}"  # Begränsa till 20k tecken per exempel
        for i, ex in enumerate(examples)
    ])

    prompt = f"""Du är expert på att analysera remissvar från svenska myndigheter.

Analysera dessa {len(examples)} exempel-remissvar från Länsstyrelsen Västra Götaland och extrahera:

1. **GEMENSAMMA STRUKTURMÖNSTER**
   - Hur är remissvaren uppbyggda?
   - Vilka avsnitt återkommer?
   - Hur inleds och avslutas de?

2. **SPRÅK OCH TON**
   - Vilka fraser och formuleringar används ofta?
   - Hur balanseras stöd och kritik?
   - Vilka verb och uttryck är vanliga?

3. **INNEHÅLLSMÖNSTER**
   - Hur refereras till egen verksamhet?
   - Hur namnges konkreta projekt?
   - Hur citeras och föreslås lagtext?

4. **PERSPEKTIV SOM LYFTS**
   - Vilka perspektiv nämns ofta?
   - Hur kopplas olika perspektiv ihop?
   - Hur prioriteras mellan perspektiv?

5. **KONKRETA EXEMPEL PÅ BRA FORMULERINGAR**
   - Ge 10+ exempel på välformulerade meningar
   - Både tillstyrkande och avstyrkande
   - Både konkreta och principiella

6. **AVVIKELSER FRÅN TIDIGARE LÄRDOMAR**
   - Finns det något i dessa exempel som INTE stämmer med tidigare dokumenterade lärdomar?
   - Nya insikter?

**EXEMPEL-REMISSVAR:**

{combined_text[:100000]}  # Begränsa total längd

**INSTRUKTION:**
Ge en detaljerad analys i markdown-format. Fokusera på KONKRETA, ÅTERANVÄNDBARA mönster och formuleringar.
"""

    try:
        client = anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY)

        response = client.messages.create(
            model=settings.ANTHROPIC_MODEL,
            max_tokens=8000,
            temperature=0.2,  # Låg temperatur för konsistent analys
            messages=[
                {"role": "user", "content": prompt}
            ]
        )

        analysis = response.content[0].text

        # Spara analys
        output_path = Path(__file__).parent.parent / "backend" / "app" / "data" / "analys_exempel_remissvar.md"
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(f"# Analys av exempel-remissvar\n\n")
            f.write(f"**Datum:** {Path(__file__).parent.parent}\n")
            f.write(f"**Antal exempel:** {len(examples)}\n\n")
            f.write("---\n\n")
            f.write(analysis)

        print(f"\n✅ Analys sparad till: {output_path}")
        print(f"   Längd: {len(analysis)} tecken")

        # Visa sammanfattning
        print("\n" + "=" * 60)
        print("📊 SAMMANFATTNING AV ANALYS")
        print("=" * 60)
        print(analysis[:1000] + "..." if len(analysis) > 1000 else analysis)
        print("\n💡 Se hela analysen i filen ovan")

    except Exception as e:
        print(f"❌ AI-analys misslyckades: {e}")


def main():
    """Huvudfunktion"""

    # Katalog med exempel
    examples_dir = Path(__file__).parent.parent / "data" / "raw_pdfs" / "Regeringen_exempel"

    if not examples_dir.exists():
        print(f"❌ Katalog hittades inte: {examples_dir}")
        return

    print("🔍 Analysverktyg för exempel-remissvar")
    print("=" * 60)
    print(f"Katalog: {examples_dir}")
    print()

    analyze_remissvar_examples(examples_dir)


if __name__ == "__main__":
    main()
