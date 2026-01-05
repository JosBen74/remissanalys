"""
Verksamhetsområdesanalys och nyckelordsbaserad relevansbed ömning
Identifierar relevanta verksamhetsområden baserat på textinnehåll
"""

import json
import re
from typing import Dict, List, Tuple, Optional
from pathlib import Path
import logging
from collections import Counter

logger = logging.getLogger(__name__)


class VerksamhetsomradeAnalyzer:
    """Analyserar verksamhetsområden och relevans baserat på nyckelord"""

    def __init__(self, seed_data_path: Optional[Path] = None):
        """
        Initialisera analyzer med verksamhetsområdesdata

        Args:
            seed_data_path: Sökväg till verksamhetsomraden_seed.json
        """
        if seed_data_path is None:
            seed_data_path = Path(__file__).parent.parent / "data" / "verksamhetsomraden_seed.json"

        self.verksamhetsområden = self._load_seed_data(seed_data_path)
        self.strategiska_prioriteringar = self._load_strategic_priorities(seed_data_path)

    def _load_seed_data(self, path: Path) -> List[Dict]:
        """Läs in verksamhetsområdesdata från JSON"""
        try:
            with open(path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            return data.get("verksamhetsområden", [])
        except Exception as e:
            logger.error(f"Kunde inte läsa seed-data: {e}")
            return []

    def _load_strategic_priorities(self, path: Path) -> List[Dict]:
        """Läs in strategiska prioriteringar från JSON"""
        try:
            with open(path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            return data.get("strategiska_prioriteringar", [])
        except Exception as e:
            logger.error(f"Kunde inte läsa strategiska prioriteringar: {e}")
            return []

    def analyze_text(self, text: str) -> Dict:
        """
        Analysera text för att identifiera relevanta verksamhetsområden

        Args:
            text: Text att analysera

        Returns:
            Dict med resultat
        """
        text_lower = text.lower()

        # Analysera verksamhetsområden
        område_scores = []
        for område in self.verksamhetsområden:
            score = self._calculate_keyword_score(text_lower, område)
            if score > 0:
                område_scores.append({
                    "namn": område["namn"],
                    "score": score,
                    "relevans": self._determine_relevance(score, område),
                    "matchade_nyckelord": self._get_matched_keywords(text_lower, område)
                })

        # Sortera efter score
        område_scores.sort(key=lambda x: x["score"], reverse=True)

        # Analysera strategiska prioriteringar
        prioriterings_matches = []
        for prioritering in self.strategiska_prioriteringar:
            matches = self._match_strategic_priority(text_lower, prioritering)
            if matches["score"] > 0:
                prioriterings_matches.append(matches)

        prioriterings_matches.sort(key=lambda x: x["score"], reverse=True)

        return {
            "verksamhetsområden": område_scores[:5],  # Top 5 mest relevanta
            "strategiska_prioriteringar": prioriterings_matches,
            "total_keyword_matches": sum(s["score"] for s in område_scores)
        }

    def _calculate_keyword_score(self, text: str, område: Dict) -> int:
        """
        Beräkna poäng baserat på nyckelordsmatchningar

        Poängsystem:
        - Högprioritet: 10 poäng per match
        - Medel: 5 poäng per match
        - Låg: 2 poäng per match
        """
        score = 0
        nyckelord = område.get("nyckelord", {})

        # Högprioritet
        for keyword in nyckelord.get("högprioritet", []):
            count = self._count_keyword_occurrences(text, keyword)
            score += count * 10

        # Medel
        for keyword in nyckelord.get("medel", []):
            count = self._count_keyword_occurrences(text, keyword)
            score += count * 5

        # Låg
        for keyword in nyckelord.get("låg", []):
            count = self._count_keyword_occurrences(text, keyword)
            score += count * 2

        return score

    def _count_keyword_occurrences(self, text: str, keyword: str) -> int:
        """Räkna förekomster av nyckelord (case-insensitive, hela ord)"""
        # Använd word boundaries för att matcha hela ord
        pattern = r'\b' + re.escape(keyword.lower()) + r'\b'
        matches = re.findall(pattern, text)
        return len(matches)

    def _get_matched_keywords(self, text: str, område: Dict) -> List[Dict]:
        """Hämta alla matchade nyckelord med antal förekomster"""
        matched = []
        nyckelord = område.get("nyckelord", {})

        for prioritet, keywords in nyckelord.items():
            for keyword in keywords:
                count = self._count_keyword_occurrences(text, keyword)
                if count > 0:
                    matched.append({
                        "nyckelord": keyword,
                        "förekomster": count,
                        "prioritet": prioritet
                    })

        return matched

    def _determine_relevance(self, score: int, område: Dict) -> str:
        """
        Bestäm relevans baserat på poäng och områdets prioritet

        Tröskelvärden:
        - Hög: score >= 30 eller (score >= 15 och prioritet == "Hög")
        - Medelhög: score >= 10
        - Låg: score > 0
        """
        prioritet = område.get("prioritet", "Låg")

        if score >= 30:
            return "Hög"
        elif score >= 15 and prioritet == "Hög":
            return "Hög"
        elif score >= 10:
            return "Medelhög"
        else:
            return "Låg"

    def _match_strategic_priority(self, text: str, prioritering: Dict) -> Dict:
        """Matcha text mot strategisk prioritering"""
        score = 0
        matched_areas = []

        namn = prioritering["namn"].lower()

        # Kontrollera namn
        if namn in text:
            score += 20

        # Kontrollera fokusområden
        for fokusområde in prioritering.get("fokusområden", []):
            if fokusområde.lower() in text:
                score += 10
                matched_areas.append(fokusområde)

        # Kontrollera konkreta insatser
        for insats in prioritering.get("konkreta_insatser", []):
            if insats.lower() in text:
                score += 5
                matched_areas.append(insats)

        relevans = "Hög" if score >= 20 else "Medel" if score >= 10 else "Låg"

        return {
            "namn": prioritering["namn"],
            "score": score,
            "relevans": relevans,
            "matchade_områden": matched_areas
        }

    def get_relevant_perspectives(
        self,
        verksamhetsområde_namn: str,
        perspektiv_katalog: List[Dict]
    ) -> List[str]:
        """
        Hämta relevanta perspektiv för ett verksamhetsområde

        Args:
            verksamhetsområde_namn: Namn på verksamhetsområdet
            perspektiv_katalog: Lista med alla perspektiv

        Returns:
            Lista med perspektivnamn som är relevanta
        """
        relevanta = []

        for perspektiv in perspektiv_katalog:
            verksamhetsområden = perspektiv.get("verksamhetsområden", [])
            if verksamhetsområde_namn in verksamhetsområden:
                relevanta.append(perspektiv["perspektiv_namn"])

        return relevanta

    def suggest_missing_perspectives(
        self,
        text: str,
        behandlade_perspektiv: List[str],
        alla_perspektiv: List[Dict]
    ) -> List[Dict]:
        """
        Föreslå perspektiv som borde ha behandlats men saknas

        Args:
            text: Yttrande-text
            behandlade_perspektiv: Lista med perspektiv som behandlats
            alla_perspektiv: Alla tillgängliga perspektiv

        Returns:
            Lista med perspektiv som borde behandlats
        """
        # Identifiera relevanta verksamhetsområden
        analys = self.analyze_text(text)
        relevanta_områden = [v["namn"] for v in analys["verksamhetsområden"]
                            if v["relevans"] in ["Hög", "Medelhög"]]

        saknade = []

        for perspektiv in alla_perspektiv:
            perspektiv_namn = perspektiv["perspektiv_namn"]

            # Om perspektivet redan behandlats, skippa
            if perspektiv_namn in behandlade_perspektiv:
                continue

            # Kontrollera om perspektivet är primärt (ska alltid behandlas)
            if perspektiv.get("kategori") == "primär":
                saknade.append({
                    "perspektiv": perspektiv_namn,
                    "anledning": "Primärt perspektiv - bör alltid behandlas",
                    "relevans": "Hög"
                })
                continue

            # Kontrollera om perspektivet är relevant för identifierade verksamhetsområden
            perspektiv_områden = perspektiv.get("verksamhetsområden", [])
            gemensamma = set(perspektiv_områden) & set(relevanta_områden)

            if gemensamma and perspektiv.get("relevans_nivå") in ["Alltid", "Ofta"]:
                saknade.append({
                    "perspektiv": perspektiv_namn,
                    "anledning": f"Relevant för verksamhetsområde: {', '.join(gemensamma)}",
                    "relevans": "Medel" if perspektiv.get("relevans_nivå") == "Ofta" else "Hög"
                })

        return saknade


    def generate_summary(self, analys_resultat: Dict) -> str:
        """Generera textsammanfattning av analys"""
        områden = analys_resultat.get("verksamhetsområden", [])
        prioriteringar = analys_resultat.get("strategiska_prioriteringar", [])

        summary = "**Verksamhetsområdesanalys:**\n\n"

        if områden:
            summary += "**Identifierade verksamhetsområden:**\n"
            for område in områden[:3]:
                summary += f"- {område['namn']} (Relevans: {område['relevans']}, Score: {område['score']})\n"
        else:
            summary += "Inga tydliga verksamhetsområden identifierade.\n"

        if prioriteringar:
            summary += "\n**Strategiska prioriteringar:**\n"
            for prio in prioriteringar:
                summary += f"- {prio['namn']} (Relevans: {prio['relevans']})\n"

        return summary
