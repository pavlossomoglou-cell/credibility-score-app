# News Credibility Scorer Prototype

A minimal end-to-end prototype that scores the credibility of news articles using placeholder heuristics. It consists of a FastAPI backend that extracts article text and produces deterministic mock scores, plus a Vite + React frontend that visualises the results.

## Prerequisites

- Python 3.11+
- Node.js 20+
- Docker (optional, for containerised runs)

## Quickstart

### 1. Install backend dependencies and start the API

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn backend.main:app --reload
```

The API will listen on `http://localhost:8000`.

### 2. Install frontend dependencies and start the UI

```bash
cd frontend
npm install
npm run dev
```

The frontend runs on `http://localhost:5173` and communicates with the backend at `http://localhost:8000` by default.

### 3. Try it out with curl

Score raw text:

```bash
curl -X POST http://localhost:8000/score \
  -H "Content-Type: application/json" \
  -d '{"text": "This is a test article about science."}'
```

Score an article URL:

```bash
curl -X POST http://localhost:8000/score \
  -H "Content-Type: application/json" \
  -d '{"url": "https://example.com/some-story"}'
```

### 4. Run automated tests

```bash
pytest
```

## Docker Compose

Alternatively, launch both services together:

```bash
docker-compose up --build
```

This exposes the frontend at `http://localhost:5173` and backend at `http://localhost:8000`.

