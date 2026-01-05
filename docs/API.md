# API-dokumentation - Remissanalys

## Översikt

RESTful API för AI-analys av remissyttranden.

**Base URL:** `http://localhost:8000`

**API Version:** v1

**API Prefix:** `/api/v1`

## Autentisering

TODO: Implementera autentisering i framtida version

## Endpoints

### System

#### GET /health
Hälsokontroll

**Response:**
```json
{
  "status": "healthy",
  "version": "1.0.0"
}
```

---

### Remissyttranden

#### POST /api/v1/yttranden/upload
Ladda upp ett nytt remissyttrande (PDF)

**Request:**
- Content-Type: `multipart/form-data`
- Body:
  - `file`: PDF-fil (max 50 MB)
  - `sou_nummer`: SOU-nummer (format: "SOU 2024:01")
  - `diarienummer`: Diarienummer

**Response:**
```json
{
  "id": 1,
  "diarienummer": "123-2024",
  "sou_nummer": "SOU 2024:01",
  "status": "processed",
  "pdf_hash": "abc123...",
  "created_at": "2025-11-29T10:00:00Z"
}
```

#### GET /api/v1/yttranden
Lista remissyttranden

**Query Parameters:**
- `skip`: Offset (default: 0)
- `limit`: Antal (default: 20)
- `sou_nummer`: Filtrera på SOU

**Response:**
```json
{
  "total": 100,
  "items": [
    {
      "id": 1,
      "diarienummer": "123-2024",
      "yttrande_datum": "2024-03-15",
      "sou_nummer": "SOU 2024:01",
      "sou_titel": "Utredning om...",
      "antal_perspektiv": 12,
      "created_at": "2025-11-29T10:00:00Z"
    }
  ]
}
```

#### GET /api/v1/yttranden/{id}
Hämta specifikt remissyttrande

**Response:**
```json
{
  "id": 1,
  "diarienummer": "123-2024",
  "yttrande_datum": "2024-03-15",
  "handläggare": "Anna Andersson",
  "sou": {
    "sou_nummer": "SOU 2024:01",
    "titel": "Utredning om...",
    "ämnesområde": "Miljö"
  },
  "extraherad_text": "...",
  "perspektiv_analyser": [
    {
      "perspektiv_namn": "Regional utveckling",
      "närvaro": "Explicit",
      "konfidens": "Hög",
      "textbelägg": "..."
    }
  ]
}
```

---

### Perspektiv

#### GET /api/v1/perspektiv
Lista alla perspektiv

**Response:**
```json
[
  {
    "id": 1,
    "perspektiv_namn": "Regional utveckling",
    "kategori": "primär",
    "beskrivning": "...",
    "indikatorer": ["...", "..."],
    "aktiv": true
  }
]
```

#### GET /api/v1/perspektiv/{id}
Hämta specifikt perspektiv

---

### Analyser

#### POST /api/v1/analyser/analyze
Analysera ett yttrande

**Request:**
```json
{
  "yttrande_id": 1,
  "perspektiv_ids": [1, 2, 3],  // null = analysera alla
  "force_reanalyze": false
}
```

**Response:**
```json
{
  "yttrande_id": 1,
  "status": "completed",
  "analyser": [
    {
      "perspektiv_id": 1,
      "perspektiv_namn": "Regional utveckling",
      "närvaro": "Explicit",
      "konfidens": "Hög",
      "textbelägg": "...",
      "llm_modell": "claude-sonnet-4-5-20250929",
      "analyserad_datum": "2025-11-29T10:05:00Z"
    }
  ]
}
```

#### GET /api/v1/analyser/yttrande/{yttrande_id}
Hämta alla analyser för ett yttrande

#### GET /api/v1/analyser/perspektiv/{perspektiv_id}
Hämta alla analyser för ett perspektiv

---

### Statistik

#### GET /api/v1/statistik/översikt
Översiktsstatistik

**Response:**
```json
{
  "totalt_yttranden": 150,
  "totalt_analyser": 1800,
  "perspektiv_statistik": [
    {
      "perspektiv_namn": "Regional utveckling",
      "total_analyser": 150,
      "explicit": 85,
      "implicit": 45,
      "frånvarande": 20,
      "närvaroankel": 86.7
    }
  ]
}
```

---

## Felkoder

| Kod | Beskrivning |
|-----|-------------|
| 200 | OK |
| 201 | Created |
| 400 | Bad Request |
| 404 | Not Found |
| 422 | Validation Error |
| 500 | Internal Server Error |

## Rate Limiting

TODO: Implementera rate limiting

## Exempel

### Python
```python
import requests

# Ladda upp yttrande
files = {'file': open('yttrande.pdf', 'rb')}
data = {'sou_nummer': 'SOU 2024:01', 'diarienummer': '123-2024'}
response = requests.post('http://localhost:8000/api/v1/yttranden/upload',
                        files=files, data=data)
print(response.json())
```

### curl
```bash
# Health check
curl http://localhost:8000/health

# Lista yttranden
curl http://localhost:8000/api/v1/yttranden

# Ladda upp
curl -X POST http://localhost:8000/api/v1/yttranden/upload \
  -F "file=@yttrande.pdf" \
  -F "sou_nummer=SOU 2024:01" \
  -F "diarienummer=123-2024"
```

## Interaktiv dokumentation

FastAPI tillhandahåller automatisk interaktiv API-dokumentation:

- **Swagger UI:** http://localhost:8000/docs
- **ReDoc:** http://localhost:8000/redoc
