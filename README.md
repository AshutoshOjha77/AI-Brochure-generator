# AI Company Brochure Generator API

An asynchronous FastAPI microservice that scrapes a company’s website, uses an LLM to intelligently filter high-value sub-pages (About, Products/Curriculum, Careers), and generates—or streams—a polished company brochure in Markdown.

Built with **FastAPI**, **AsyncOpenAI**, **Google Gemini**, **Groq (automatic fallback)**, **httpx**, and **BeautifulSoup4**.

---

## Key Features

- **Two-Stage LLM Pipeline:**
  1. **Intelligent Link Filtering (Structured JSON):** Extracts all hyperlinks from a landing page and uses an LLM with JSON mode to select only brochure-relevant sub-pages (`About`, `Careers`, `Products`).
  2. **Brochure Synthesis (Standard & Live Streaming):** Scrapes the landing page and filtered sub-pages concurrently, truncates context to stay within token budgets, and generates a structured Markdown brochure.
- **Multi-Provider Resilience (`Gemini → Groq` Fallback):** Uses Google Gemini (`gemini-3.5-flash-lite`) as the primary model and automatically falls back to Groq (`llama-3.3-70b-versatile`) during upstream rate limits or `503` demand spikes.
- **Fully Asynchronous I/O:** Uses `httpx.AsyncClient`, `asyncio.gather()`, and `AsyncOpenAI` so concurrent web scraping and LLM streaming never block the FastAPI event loop.
- **Strict Input/Output Validation:** Validates request URLs and response payloads using Pydantic v2 schemas.

---

## Project Structure

```text
.
├── app/
│   ├── main.py          # FastAPI application & REST/streaming endpoints
│   ├── schemas.py       # Pydantic request & response models
│   ├── scraper.py       # Async HTML fetcher & BeautifulSoup cleaner
│   └── service.py       # Prompt builders, link selector & Gemini/Groq LLM logic
├── .env.example         # Environment variable template
├── .gitignore
├── pyproject.toml       # Project dependencies (managed via uv)
├── uv.lock              # Locked dependency versions
└── README.md
```

---

## Quickstart

### 1. Clone the Repository
```bash
git clone https://github.com<your-username>/<your-repo-name>.git
cd <your-repo-name>
```

### 2. Install Dependencies with `uv`
```bash
uv sync
```
*(Alternatively, create a virtual environment and install via `pip install fastapi uvicorn httpx beautifulsoup4 openai python-dotenv`.)*

### 3. Configure Environment Variables
Copy `.env.example` to `.env` and add your API keys:
```bash
cp .env.example .env
```

```env
GEMINI_API_KEY=your_google_gemini_api_key
GROQ_API_KEY=your_groq_api_key
```

### 4. Run the FastAPI Server
```bash
uv run uvicorn app.main:app --reload
```
Open **`http://127.0.0`** in your browser to test the endpoints interactively via Swagger UI.

---

## API Endpoints

### 1. Generate Brochure (JSON Response)
**`POST /brochure`**

**Request Body:**
```json
{
  "company_name": "Hugging Face",
  "url": "https://huggingface.co"
}
```

**Response (`200 OK`):**
```json
{
  "company_name": "Hugging Face",
  "url": "https://huggingface.co",
  "brochure_markdown": "# Hugging Face\n\n## Who We Are\n..."
}
```

---

### 2. Stream Brochure Live (Chunked Text Stream)
**`POST /brochure/stream`**

**Request Body:**
```json
{
  "company_name": "Hugging Face",
  "url": "https://huggingface.co"
}
```

**Response (`200 OK` — `text/plain` stream):**
Streams generated Markdown tokens in real time as they arrive from the LLM.

---

## Tech Stack

- **Backend Framework:** FastAPI, Uvicorn, Pydantic v2
- **LLM Clients & Providers:** OpenAI Python SDK (`AsyncOpenAI`), Google Gemini API, Groq API
- **Web Scraping & Parsing:** `httpx`, `BeautifulSoup4`
- **Package Management:** `uv`
