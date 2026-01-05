"""
Service för att ladda exempel-remissvar för few-shot learning
"""

from pathlib import Path
from typing import List, Dict
import random
from .pdf_processor import PDFProcessor


class ExampleLoader:
    """Laddar exempel-remissvar för att förbättra AI-generering"""

    def __init__(self):
        self.pdf_processor = PDFProcessor()
        self.examples_dir = Path(__file__).parent.parent / "data" / "../../../data/raw_pdfs/Regeringen_exempel"
        self._cached_examples = None

    def load_examples(self, num_examples: int = 2, max_chars_per_example: int = 3000) -> List[Dict]:
        """
        Ladda exempel-remissvar för few-shot learning

        Args:
            num_examples: Antal exempel att ladda (default 2)
            max_chars_per_example: Max antal tecken per exempel (för att spara tokens)

        Returns:
            Lista med exempel-dictionaries
        """
        # Använd cache om tillgänglig
        if self._cached_examples is None:
            self._cached_examples = self._load_all_examples()

        # Välj slumpmässiga exempel (för variation)
        if len(self._cached_examples) <= num_examples:
            selected = self._cached_examples
        else:
            selected = random.sample(self._cached_examples, num_examples)

        # Begränsa längden för att spara tokens
        return [
            {
                **example,
                'text': example['text'][:max_chars_per_example] + "..." if len(example['text']) > max_chars_per_example else example['text']
            }
            for example in selected
        ]

    def _load_all_examples(self) -> List[Dict]:
        """Ladda alla exempel från katalogen"""
        if not self.examples_dir.exists():
            return []

        examples = []
        pdf_files = list(self.examples_dir.glob("*.pdf"))

        for pdf_path in pdf_files:
            try:
                result = self.pdf_processor.extract_text(pdf_path)
                examples.append({
                    'filename': pdf_path.name,
                    'text': result['text'],
                    'char_count': len(result['text']),
                    'metadata': result.get('metadata', {})
                })
            except Exception as e:
                print(f"Warning: Could not load example {pdf_path.name}: {e}")
                continue

        return examples

    def get_examples_as_prompt_text(self, num_examples: int = 2) -> str:
        """
        Hämta exempel formaterade som prompt-text för few-shot learning

        Returns:
            Formaterad sträng med exempel
        """
        examples = self.load_examples(num_examples=num_examples, max_chars_per_example=2500)

        if not examples:
            return ""

        prompt_text = "**EXEMPEL PÅ REMISSVAR FRÅN LÄNSSTYRELSEN VG:**\n\n"
        prompt_text += "Nedan följer verkliga exempel på hur Länsstyrelsen Västra Götaland skriver remissvar. Följ samma stil, struktur och ton:\n\n"

        for i, example in enumerate(examples, 1):
            prompt_text += f"**EXEMPEL {i}:** (från {example['filename']})\n\n"
            prompt_text += "```\n"
            prompt_text += example['text']
            prompt_text += "\n```\n\n"
            prompt_text += "---\n\n"

        prompt_text += "**VIKTIGT:** Använd samma formella ton, strukturella uppbyggnad och språkliga mönster som i exemplen ovan när du skriver det nya remissvaret.\n\n"

        return prompt_text

    def get_key_phrases(self) -> List[str]:
        """
        Extrahera nyckelfraser från exempel (för prompt enhancement)

        Returns:
            Lista med återkommande fraser
        """
        return [
            "Länsstyrelsen ställer sig positiva till",
            "Vi tillstyrker",
            "Länsstyrelsen välkomnar",
            "Vi förordar",
            "Länsstyrelsen delar inte synpunkten",
            "Länsstyrelsen vidhåller",
            "Länsstyrelsen befarar",
            "i allt väsentligt",
            "Det är dock viktigt för Länsstyrelsen att",
            "För att effektivisera processen",
            "Det framgår inte om",
            "Länsstyrelsen anser att det bör utredas",
            "Detta bör regleras i författning",
            "Denna handling har godkänts digitalt och saknar därför namnunderskrift"
        ]
