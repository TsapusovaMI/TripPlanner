# 🌍 TripPlanner API

AI-powered travel itinerary generator.  
Send a destination, duration and preferences — get back a structured JSON trip plan with day-by-day schedule, places, budget estimates and travel tips.

Built with **FastAPI** + **OpenAI-compatible LLM API** (Ollama / OpenAI / OpenRouter / vLLM).

---

## Features

- 🗓 Day-by-day itinerary generation via LLM
- 🎛 Adjustable `temperature` for creative vs conservative plans
- 📦 Guaranteed valid JSON through Pydantic structured output
- 🔌 Works with any OpenAI-compatible endpoint
- ⚡ Async FastAPI with auto-generated Swagger docs

---

## Tech Stack

| Technology | Role |
|---|---|
| Python | Core language |
| FastAPI | HTTP API framework |
| Pydantic | Request/response validation & structured output |
| OpenAI SDK | Unified async client for any LLM provider |
| Ollama | Local LLM inference (default) |

---

## Quick Start (PowerShell 7)

```powershell
# 1. Clone the repo
git clone https://github.com/TsapusovaMI/TripPlanner.git
Set-Location TripPlanner

# 2. Create & activate virtual environment
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# 3. Install dependencies
pip install -r requirements.txt

# 4. Configure environment
Copy-Item .env.example .env
# Edit .env — set your LLM provider settings

# 5. Start Ollama and pull a model (if using Ollama)
ollama pull qwen2.5:14b

# 6. Run the server
uvicorn app.main:app --reload --port 8000
```

Open **http://localhost:8000/docs** for interactive Swagger UI.

---

## Example Request

```powershell
$body = @{
    destination = "Paris, France"
    days        = 2
    interests   = @("food", "museums")
    budget      = "medium"
} | ConvertTo-Json

Invoke-RestMethod -Uri http://localhost:8000/api/v1/trip `
    -Method Post `
    -ContentType "application/json" `
    -Body $body | ConvertTo-Json -Depth 10
```

### Example Response

```json
{
  "destination": "Paris, France",
  "days": 2,
  "budget": "medium",
  "total_estimated_cost_usd": 600.5,
  "itinerary": [
    {
      "day": 1,
      "title": "Museum Hopping and French Cuisine",
      "places": [
        {
          "name": "Louvre Museum",
          "description": "Explore the world's largest art museum.",
          "estimated_cost_usd": 25.5,
          "tip": "Arrive early to beat the crowds."
        }
      ]
    }
  ],
  "packing_tips": ["Pack lightweight clothing suitable for walking."],
  "general_advice": ["Purchase tickets for major attractions in advance."]
}
```

---

## Configuration

All settings live in `.env`:

| Variable | Description | Example |
|---|---|---|
| `LLM_API_BASE` | OpenAI-compatible base URL | `http://localhost:11434/v1` |
| `LLM_API_KEY` | API key (`ollama` for local) | `ollama` |
| `LLM_MODEL` | Model identifier | `qwen2.5:14b` |
| `LLM_DEFAULT_TEMPERATURE` | Sampling temperature (0.0–2.0) | `0.7` |

### Provider Examples

| Provider | `LLM_API_BASE` | `LLM_MODEL` |
|---|---|---|
| Ollama (local) | `http://localhost:11434/v1` | `qwen2.5:14b` |
| OpenAI | `https://api.openai.com/v1` | `gpt-4o-mini` |
| OpenRouter | `https://openrouter.ai/api/v1` | `meta-llama/llama-3.1-8b-instruct:free` |
| vLLM (local) | `http://localhost:8000/v1` | `Qwen/Qwen2.5-14B-Instruct` |

---

## Project Structure

```
TripPlanner/
├── app/
│   ├── __init__.py        # Package init
│   ├── main.py            # FastAPI entry point & endpoints
│   ├── config.py          # Settings via pydantic-settings
│   ├── models.py          # Pydantic schemas (request / response)
│   ├── llm_client.py      # Async OpenAI-compatible LLM client
│   └── prompts.py         # System & user prompt templates
├── .env                   # Environment template
├── .gitignore
├── requirements.txt
└── README.md
```

---

## API Endpoints

| Method | Path | Description |
|---|---|---|
| `POST` | `/api/v1/trip` | Generate a travel itinerary |
| `GET` | `/health` | Liveness probe |

---

## License

MIT
