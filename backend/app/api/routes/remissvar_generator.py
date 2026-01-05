"""
API endpoints för remissvar-generering
"""

from fastapi import APIRouter, UploadFile, File, HTTPException, BackgroundTasks
from fastapi.responses import FileResponse
from pydantic import BaseModel
from typing import List, Optional, Dict
from pathlib import Path
import json
import logging
from datetime import datetime
import anthropic
import tempfile

from ...services.pdf_processor import PDFProcessor
from ...services.web_scraper import WebScraper
from ...services.example_loader import ExampleLoader
from ...services.docx_exporter import DOCXExporter
from ...core.config import settings

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/remissvar", tags=["remissvar"])


# === MODELS ===

class FetchFromURLRequest(BaseModel):
    """Request för att hämta SOU från URL"""
    url: str

class GenerateRemissvarRequest(BaseModel):
    """Request för att generera remissvar"""
    sou_text: Optional[str] = None  # Om text redan extraherad
    context: Optional[Dict] = None  # Kontext (erfarenheter, referenser, etc.)


class GenerateRemissvarResponse(BaseModel):
    """Response med genererat remissvar"""
    remissvar_text: str
    metadata: Dict
    validation_status: Optional[Dict] = None


class ValidationItem(BaseModel):
    """En valideringspunkt"""
    section: str
    item: str
    checked: bool
    comment: Optional[str] = None


class ValidationRequest(BaseModel):
    """Request för validering"""
    remissvar_id: str
    validation_items: List[ValidationItem]


class ExportDOCXRequest(BaseModel):
    """Request för DOCX-export"""
    remissvar_text: str
    sou_title: str
    sou_number: str
    department: str = "Justitiedepartementet"
    department_email: str = "ju.remissvar@regeringskansliet.se"
    er_beteckning: Optional[str] = None
    datum: Optional[str] = None
    arendebeteckning: Optional[str] = None


# === HELPER FUNCTIONS ===

def load_perspektiv_catalog() -> Dict:
    """Ladda perspektivkatalog"""
    data_dir = Path(__file__).parent.parent.parent / "data"
    with open(data_dir / "perspektiv_katalog_utokad.json", "r", encoding="utf-8") as f:
        return json.load(f)


def load_lardomar() -> str:
    """Ladda lärdomar"""
    data_dir = Path(__file__).parent.parent.parent / "data"
    lardomar_path = data_dir / "lardomar_remissvar.md"
    if lardomar_path.exists():
        with open(lardomar_path, "r", encoding="utf-8") as f:
            return f.read()
    return ""


def build_prompt(sou_text: str, context: Optional[Dict] = None, use_examples: bool = True) -> str:
    """Bygg prompt för LLM med few-shot learning"""

    lardomar = load_lardomar()

    # Ladda exempel för few-shot learning
    example_text = ""
    if use_examples:
        try:
            example_loader = ExampleLoader()
            example_text = example_loader.get_examples_as_prompt_text(num_examples=2)
        except Exception as e:
            logger.warning(f"Could not load examples: {e}")
            example_text = ""

    # Kontext-text
    kontext_text = ""
    if context:
        if context.get("erfarenheter"):
            kontext_text += "\n**LÄNSSTYRELSENS ERFARENHETER:**\n"
            for erf in context["erfarenheter"]:
                kontext_text += f"- {erf}\n"

        if context.get("referenser"):
            kontext_text += "\n**REFERENSER:**\n"
            for ref in context["referenser"]:
                kontext_text += f"- {ref}\n"

        if context.get("prioriterade_forslag"):
            kontext_text += "\n**PRIORITERADE FÖRSLAG:**\n"
            for forslag in context["prioriterade_forslag"]:
                kontext_text += f"- {forslag}\n"

    prompt = f"""Du är expert på att skriva remissvar för Länsstyrelsen Västra Götaland.

**UPPGIFT:** Skapa ett utkast till remissvar på den bifogade SOU-utredningen.

{example_text}

**LÄNSSTYRELSENS KONTEXT:**
- Myndighet: Länsstyrelsen Västra Götaland
- Strategiska prioriteringar: Grön omställning, Civilt försvar, Demokrati
- Särskild roll: Vattenmyndighet Västerhavet, civilområdesansvarig

**28 PERSPEKTIV:**
- 4 PRIMÄRA (alltid): Regional utveckling, Juridiska aspekter, Civilt försvar, Demokrati
- 24 SEKUNDÄRA (när relevant): Se perspektivkatalog

**VIKTIGA PRINCIPER (från lärdomar v2.0):**
1. Konkret före teoretiskt - visa vad Länsstyrelsen redan gör
2. Lösningsorienterat språk - "möjliggörande lösningar"
3. Balansera kritik med support - alltid konstruktivt
4. Namnge specifika projekt - t.ex. "järnvägen Göteborg-Borås"
5. Textförslag för varje viktigt perspektiv
6. Graderad kritik - mild/medel/stark beroende på situation
7. Transparent osäkerhet - uttryck öppet när något är oklart
8. Ekonomiska förbehåll - när det påverkar Länsstyrelsens resurser

**DOKUMENTSTRUKTUR:**
- Inledning: "[Myndighet] yttrar sig över [dokument]"
- Sammanfattning: 1-3 meningar, tydligt ställningstagande
- Huvuddel: Strukturerad efter remissens kapitel
- Avslutning: "De som medverkat i beslutet" + "Denna handling har godkänts digitalt..."

{kontext_text}

**SOU-TEXT ATT ANALYSERA:**
{sou_text[:35000]}

**BÖRJA SKRIVA REMISSVARET:**
Följ exakt samma stil, ton och struktur som i exemplen ovan. Använd graderad kritik, balansera stöd och kritik, och ge konkreta exempel från Länsstyrelsens verksamhet.
"""

    return prompt


# === ENDPOINTS ===

@router.post("/fetch-url")
async def fetch_from_url(request: FetchFromURLRequest):
    """Hämta SOU från URL (regeringen.se)"""

    try:
        scraper = WebScraper()
        result = scraper.fetch_from_url(request.url)

        return {
            "url": request.url,
            "text": result["text"],
            "metadata": result["metadata"],
            "char_count": len(result["text"]),
            "source_type": result["metadata"].get("source_type", "unknown")
        }

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"URL-hämtning misslyckades: {e}")
        raise HTTPException(status_code=500, detail=f"Fel vid hämtning från URL: {str(e)}")


@router.post("/upload-pdf")
async def upload_pdf(file: UploadFile = File(...)):
    """Ladda upp PDF och extrahera text"""

    if not file.filename.endswith('.pdf'):
        raise HTTPException(status_code=400, detail="Endast PDF-filer tillåtna")

    # Spara temporärt (plattformsoberoende)
    temp_dir = Path(tempfile.gettempdir()) / "remissanalys"
    temp_dir.mkdir(exist_ok=True, parents=True)

    temp_path = temp_dir / file.filename

    try:
        # Spara fil
        with open(temp_path, "wb") as f:
            content = await file.read()
            f.write(content)

        # Extrahera text
        processor = PDFProcessor()
        result = processor.extract_text(temp_path)

        return {
            "filename": file.filename,
            "text": result["text"],
            "metadata": result["metadata"],
            "char_count": len(result["text"])
        }

    except Exception as e:
        logger.error(f"PDF-bearbetning misslyckades: {e}")
        raise HTTPException(status_code=500, detail=f"Fel vid PDF-bearbetning: {str(e)}")

    finally:
        # Städa upp
        if temp_path.exists():
            temp_path.unlink()


@router.post("/generate", response_model=GenerateRemissvarResponse)
async def generate_remissvar(request: GenerateRemissvarRequest):
    """Generera remissvar med AI"""

    if not request.sou_text:
        raise HTTPException(status_code=400, detail="SOU-text saknas")

    try:
        # Bygg prompt
        prompt = build_prompt(request.sou_text, request.context)

        # Anropa Claude API
        client = anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY)

        response = client.messages.create(
            model=settings.ANTHROPIC_MODEL,
            max_tokens=16000,
            temperature=0.3,
            messages=[
                {"role": "user", "content": prompt}
            ]
        )

        remissvar_text = response.content[0].text

        # Metadata
        metadata = {
            "generated_at": datetime.now().isoformat(),
            "model": settings.ANTHROPIC_MODEL,
            "char_count": len(remissvar_text),
            "context_provided": request.context is not None
        }

        return GenerateRemissvarResponse(
            remissvar_text=remissvar_text,
            metadata=metadata
        )

    except Exception as e:
        logger.error(f"Remissvar-generering misslyckades: {e}")
        raise HTTPException(status_code=500, detail=f"Fel vid generering: {str(e)}")


@router.get("/checklist")
async def get_validation_checklist():
    """Hämta valideringschecklista"""

    data_dir = Path(__file__).parent.parent.parent / "data"
    checklist_path = data_dir / "valideringschecklista_remissvar.md"

    if not checklist_path.exists():
        raise HTTPException(status_code=404, detail="Checklista hittades inte")

    with open(checklist_path, "r", encoding="utf-8") as f:
        checklist_md = f.read()

    # Parsa checklistan till strukturerad data
    # (Förenklad version - kan förbättras)
    sections = []
    current_section = None
    current_items = []

    for line in checklist_md.split("\n"):
        if line.startswith("## ✅ SEKTION"):
            if current_section:
                sections.append({
                    "name": current_section,
                    "items": current_items
                })
            current_section = line.replace("## ✅ SEKTION ", "").strip()
            current_items = []
        elif line.strip().startswith("- [ ]"):
            item = line.strip()[6:]  # Ta bort "- [ ] "
            current_items.append({
                "text": item,
                "checked": False
            })

    if current_section:
        sections.append({
            "name": current_section,
            "items": current_items
        })

    return {
        "sections": sections,
        "total_items": sum(len(s["items"]) for s in sections)
    }


@router.post("/validate")
async def validate_remissvar(request: ValidationRequest):
    """Spara valideringsresultat"""

    # Spara validering (kan lagras i databas senare)
    validation_dir = Path(tempfile.gettempdir()) / "remissanalys" / "validations"
    validation_dir.mkdir(parents=True, exist_ok=True)

    validation_path = validation_dir / f"{request.remissvar_id}_validation.json"

    validation_data = {
        "remissvar_id": request.remissvar_id,
        "validated_at": datetime.now().isoformat(),
        "items": [item.dict() for item in request.validation_items],
        "total_items": len(request.validation_items),
        "checked_items": sum(1 for item in request.validation_items if item.checked),
        "completion_rate": sum(1 for item in request.validation_items if item.checked) / len(request.validation_items) * 100
    }

    with open(validation_path, "w", encoding="utf-8") as f:
        json.dump(validation_data, f, indent=2, ensure_ascii=False)

    return validation_data


@router.get("/export/{remissvar_id}")
async def export_remissvar(remissvar_id: str, format: str = "md"):
    """Exportera remissvar som fil"""

    # Hämta remissvar (kan hämtas från databas senare)
    remissvar_dir = Path(tempfile.gettempdir()) / "remissanalys" / "remissvar"
    remissvar_path = remissvar_dir / f"{remissvar_id}.md"

    if not remissvar_path.exists():
        raise HTTPException(status_code=404, detail="Remissvar hittades inte")

    if format == "md":
        return FileResponse(
            path=remissvar_path,
            media_type="text/markdown",
            filename=f"remissvar_{remissvar_id}.md"
        )
    elif format == "docx":
        # TODO: Konvertera till DOCX med pandoc eller python-docx
        raise HTTPException(status_code=501, detail="DOCX-export inte implementerad ännu")
    else:
        raise HTTPException(status_code=400, detail="Okänt format")


@router.post("/export-docx")
async def export_remissvar_docx(request: ExportDOCXRequest):
    """
    Exportera remissvar som formaterad DOCX enligt Länsstyrelsens mall
    """
    try:
        logger.info("Skapar DOCX-export...")

        # Skapa DOCXExporter
        exporter = DOCXExporter()

        # Skapa dokument
        doc = exporter.create_remissvar_docx(
            remissvar_text=request.remissvar_text,
            sou_title=request.sou_title,
            sou_number=request.sou_number,
            department=request.department,
            department_email=request.department_email,
            er_beteckning=request.er_beteckning,
            datum=request.datum,
            arendebeteckning=request.arendebeteckning
        )

        # Spara till temporär fil
        temp_dir = Path(tempfile.gettempdir()) / "remissanalys" / "exports"
        temp_dir.mkdir(parents=True, exist_ok=True)

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"remissvar_{timestamp}.docx"
        output_path = temp_dir / filename

        exporter.save_document(doc, output_path)

        logger.info(f"DOCX skapad: {output_path}")

        # Returnera filen
        return FileResponse(
            path=output_path,
            media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            filename=filename,
            headers={"Content-Disposition": f"attachment; filename={filename}"}
        )

    except Exception as e:
        logger.error(f"DOCX-export misslyckades: {e}")
        raise HTTPException(status_code=500, detail=f"DOCX-export misslyckades: {str(e)}")


@router.get("/context-template")
async def get_context_template():
    """Hämta mall för kontext-JSON"""

    template = {
        "erfarenheter": [
            "Tidiga för-samråd sedan 2020 med goda resultat",
            "Tvärkompetenta team för helhetsinriktad prövning",
            "Möjliggörande lösningar istället för hinder"
        ],
        "referenser": [
            "Landshövding Stens skrivelse om kompensatoriska åtgärder (DATUM)",
            "Miljöprövningsmyndighet-underlag från Jakob Lindahl"
        ],
        "prioriterade_forslag": [
            "Förslag X.X.X - Beskrivning",
            "Järnvägen Göteborg-Borås"
        ],
        "regionala_exempel": [
            "Västsveriges infrastrukturskuld",
            "Effektbrist i elförsörjningen"
        ]
    }

    return template
