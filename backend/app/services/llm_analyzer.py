"""
LLM-baserad analys av perspektiv
Använder Anthropic Claude API för att identifiera perspektiv i remissyttranden
"""

import anthropic
from typing import Dict, List, Optional
import logging
import json

from ..core.config import settings

logger = logging.getLogger(__name__)


class LLMAnalyzer:
    """Hanterar LLM-baserad perspektivanalys"""

    def __init__(self):
        self.client = anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY)
        self.model = settings.ANTHROPIC_MODEL
        self.max_tokens = settings.ANTHROPIC_MAX_TOKENS
        self.temperature = settings.ANTHROPIC_TEMPERATURE

    def analyze_perspective(
        self,
        text: str,
        perspektiv_namn: str,
        perspektiv_beskrivning: str,
        indikatorer: List[str],
        verksamhetsområden: Optional[List[str]] = None,
        strategiska_prioriteringar: Optional[List[str]] = None
    ) -> Dict:
        """
        Analysera ett specifikt perspektiv i yttrande-texten

        Args:
            text: Yttrande-text att analysera
            perspektiv_namn: Namn på perspektivet
            perspektiv_beskrivning: Beskrivning av perspektivet
            indikatorer: Lista med indikatorer för perspektivet
            verksamhetsområden: Lista med relevanta verksamhetsområden (valfritt)
            strategiska_prioriteringar: Lista med strategiska prioriteringar (valfritt)

        Returns:
            Dict med analysresultat
        """
        prompt = self._build_perspective_prompt(
            text, perspektiv_namn, perspektiv_beskrivning, indikatorer,
            verksamhetsområden, strategiska_prioriteringar
        )

        try:
            response = self.client.messages.create(
                model=self.model,
                max_tokens=self.max_tokens,
                temperature=self.temperature,
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )

            result_text = response.content[0].text
            result = self._parse_analysis_result(result_text)

            logger.info(f"Perspektiv '{perspektiv_namn}' analyserat: {result['närvaro']}")
            return result

        except Exception as e:
            logger.error(f"LLM-analys misslyckades för '{perspektiv_namn}': {e}")
            raise

    def _build_perspective_prompt(
        self,
        text: str,
        perspektiv_namn: str,
        perspektiv_beskrivning: str,
        indikatorer: List[str],
        verksamhetsområden: Optional[List[str]] = None,
        strategiska_prioriteringar: Optional[List[str]] = None
    ) -> str:
        """Bygg prompt för perspektivanalys med verksamhetsområdeskontext"""

        indikatorer_text = "\n".join([f"- {ind}" for ind in indikatorer])

        # Lägg till kontext om verksamhetsområden
        kontext = ""
        if verksamhetsområden:
            kontext += f"\n**RELEVANTA VERKSAMHETSOMRÅDEN:**\n"
            kontext += "\n".join([f"- {vo}" for vo in verksamhetsområden])

        if strategiska_prioriteringar:
            kontext += f"\n\n**STRATEGISKA PRIORITERINGAR:**\n"
            kontext += "\n".join([f"- {sp}" for sp in strategiska_prioriteringar])
            kontext += "\n(Dessa tre prioriteringar genomsyrar all verksamhet på Länsstyrelsen)"

        prompt = f"""Du är en expertanalytiker som utvärderar remissyttranden från Länsstyrelsen Västra Götaland.

**LÄNSSTYRELSENS KONTEXT:**
Länsstyrelsen Västra Götaland är regeringens företrädare i länet och ansvarar för statlig förvaltning inom 10 verksamhetsområden. Myndigheten har särskilt fokus på tre strategiska prioriteringar: Grön omställning, Civilt försvar och Demokrati.
{kontext}

**ANALYSUPPGIFT:**
Din uppgift är att analysera om följande perspektiv behandlas i yttrandet:

**PERSPEKTIV: {perspektiv_namn}**

{perspektiv_beskrivning}

**INDIKATORER:**
{indikatorer_text}

**YTTRANDE ATT ANALYSERA:**
{text[:10000]}

**BEDÖMNINGSKRITERIER:**
Bedöm om perspektivet "{perspektiv_namn}" behandlas i yttrandet.

Svara i följande JSON-format:
{{
  "närvaro": "Explicit" | "Implicit" | "Frånvarande",
  "konfidens": "Hög" | "Medel" | "Låg",
  "textbelägg": "Exakta citat från texten som stödjer din bedömning (eller tom sträng om frånvarande)",
  "relevansgrad": 1-3 (endast om frånvarande, annars null),
  "motivering": "Kort förklaring av din bedömning",
  "koppling_till_verksamhetsområde": "Vilka verksamhetsområden är detta perspektiv relevant för (eller null)"
}}

**DEFINITIONER:**
- **Explicit**: Perspektivet behandlas direkt och tydligt med specifika resonemang eller ställningstaganden
- **Implicit**: Perspektivet berörs indirekt eller är underförstått i diskussionen
- **Frånvarande**: Perspektivet behandlas inte alls

**KONFIDENS:**
- **Hög**: Mycket tydlig och säker bedömning med klara textbelägg
- **Medel**: Rimlig bedömning men textbeläggen är inte helt entydiga
- **Låg**: Osäker bedömning, kan tolkas på flera sätt

**RELEVANSGRAD** (endast för frånvarande perspektiv):
Bedöm relevansgraden baserat på yttrandets ämnesområde och Länsstyrelsens verksamhetsområden:
- **1**: Låg relevans - perspektivet är troligen inte relevant för denna SOU
- **2**: Medel relevans - perspektivet kunde varit relevant att behandla
- **3**: Hög relevans - perspektivet borde definitivt ha behandlats givet Länsstyrelsens ansvar

**VIKTIGT:**
- Använd endast information från texten, hitta inte på saker
- Vid tvivel mellan Explicit och Implicit, välj den mer försiktiga bedömningen
- Relevansgraden ska spegla om perspektivet BORDE ha behandlats, inte bara om det kunde

Ge enbart JSON-svaret utan ytterligare text."""

        return prompt

    def _parse_analysis_result(self, result_text: str) -> Dict:
        """Parse LLM-svar till strukturerad data"""
        try:
            # Försök extrahera JSON från svaret
            result_text = result_text.strip()

            # Ta bort eventuella markdown-markeringar
            if result_text.startswith("```json"):
                result_text = result_text[7:]
            if result_text.startswith("```"):
                result_text = result_text[3:]
            if result_text.endswith("```"):
                result_text = result_text[:-3]

            result = json.loads(result_text.strip())

            # Validera obligatoriska fält
            required_fields = ["närvaro", "konfidens", "textbelägg"]
            for field in required_fields:
                if field not in result:
                    raise ValueError(f"Saknat fält i LLM-svar: {field}")

            return result

        except json.JSONDecodeError as e:
            logger.error(f"Kunde inte parse LLM-svar som JSON: {e}")
            logger.error(f"Svar: {result_text}")
            raise ValueError(f"Ogiltigt JSON-svar från LLM: {e}")

    def analyze_multiple_perspectives(
        self,
        text: str,
        perspektiv_list: List[Dict]
    ) -> List[Dict]:
        """
        Analysera flera perspektiv i batch

        Args:
            text: Yttrande-text
            perspektiv_list: Lista med perspektiv att analysera

        Returns:
            Lista med analysresultat
        """
        results = []

        for perspektiv in perspektiv_list:
            try:
                result = self.analyze_perspective(
                    text=text,
                    perspektiv_namn=perspektiv["perspektiv_namn"],
                    perspektiv_beskrivning=perspektiv["beskrivning"],
                    indikatorer=perspektiv.get("indikatorer", [])
                )

                results.append({
                    "perspektiv_id": perspektiv["id"],
                    "perspektiv_namn": perspektiv["perspektiv_namn"],
                    **result
                })

            except Exception as e:
                logger.error(f"Kunde inte analysera perspektiv {perspektiv['perspektiv_namn']}: {e}")
                # Fortsätt med nästa perspektiv

        return results
