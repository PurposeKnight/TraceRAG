# TraceRAG

A full-stack Retrieval-Augmented Generation (RAG) system built with FastAPI, React, MongoDB, and an optional OpenAI provider.

![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=flat&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.104-009688?style=flat&logo=fastapi&logoColor=white)
![React](https://img.shields.io/badge/React-18-61DAFB?style=flat&logo=react&logoColor=black)
![MongoDB](https://img.shields.io/badge/MongoDB-7.0-47A248?style=flat&logo=mongodb&logoColor=white)
![TypeScript](https://img.shields.io/badge/TypeScript-5-3178C6?style=flat&logo=typescript&logoColor=white)

## Features

- **RAG Chat Interface** — Ask questions and get AI-powered answers with source citations
- **Vector Search** — Semantic similarity search powered by MongoDB Atlas Vector Search
- **Citation Display** — See exactly which documents informed each answer with relevance scores
- **Performance Metrics** — Real-time latency tracking and token usage monitoring
- **Dark Mode UI** — Premium glassmorphism design with smooth animations
- **RESTful API** — Fully documented FastAPI backend with OpenAPI/Swagger
- **Evaluation baseline** — Deterministic answer/context quality metrics via `/evaluation`
- **Zero-key local mode** — Runs immediately with a bundled knowledge base; MongoDB and OpenAI are optional

## Architecture

```
┌─────────────────────────────────────────────────────┐
│                   React Frontend                     │
│      (Chat UI • Citations • Metrics Display)        │
└────────────────────────┬────────────────────────────┘
                         │ HTTP
┌────────────────────────▼────────────────────────────┐
│               FastAPI Backend (LangChain)            │
│  ┌────────────┐  ┌──────────┐  ┌────────────────┐  │
│  │ RAG Engine │──│  Prompt  │──│ LLM (OpenAI)   │  │
│  └─────┬──────┘  └──────────┘  └───────┬────────┘  │
│        │                               │            │
│  ┌─────▼─────────────────┐  ┌─────────▼──────────┐ │
│  │ Vector Search (Mongo) │  │ Monitoring Service │ │
│  └───────────────────────┘  └────────────────────┘ │
└─────────────────────────────────────────────────────┘
```

## Quick Start

### Prerequisites

- Python 3.11+
- Node.js 18+
- MongoDB (optional for local mode)
- OpenAI API key (optional; only needed for hosted LLM mode)

### 1. Clone and Setup

```bash
git clone https://github.com/your-username/rag-pipeline.git
cd rag-pipeline
```

### 2. Backend Setup

```bash
cd backend
python -m venv venv

# Windows
venv\Scripts\activate
# Linux/Mac
source venv/bin/activate

pip install -r requirements.txt
cp .env.example .env
# Local mode is ready without an API key
```

### 3. Frontend Setup

```bash
cd frontend
npm install
cp .env.example .env
```

### 4. Seed Sample Documents

```bash
cd backend
python -m scripts.seed_documents
```

### 5. Start Development

```bash
# Terminal 1: Backend
cd backend
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Terminal 2: Frontend
cd frontend
npm start
```

- **Backend**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs
- **Frontend**: http://localhost:3000

### Windows one-command launcher

From the repository root in PowerShell:

```powershell
.\run-local.cmd -Install
```

The `.cmd` wrapper launches PowerShell with a process-only execution-policy
bypass, so it also works when scripts are disabled by default. The launcher
waits for both ports and writes startup logs to `runtime/`. No API key or
MongoDB is required for the default chat experience.

Use `http://localhost:3000` for the UI. Port `8000` is the backend API;
`http://localhost:8000/` shows its links, and `http://localhost:8000/docs`
opens the interactive API documentation.

### Docker Compose (Alternative)

```bash
cp .env.example .env
docker-compose up --build
```

To use OpenAI instead, set `LLM_PROVIDER=openai`, `LOCAL_MODE=false`, and provide
`OPENAI_API_KEY` in `.env`.

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/health` | Health check |
| `POST` | `/chat` | Send RAG query |
| `GET` | `/info` | API information |
| `GET` | `/metrics` | Usage metrics |
| `GET` | `/metrics/recent` | Recent request metrics |
| `POST` | `/evaluation` | Evaluate a batch with deterministic baseline metrics |
| `GET` | `/evaluation/history` | Evaluation batches recorded by this process |
| `GET` | `/docs` | OpenAPI documentation |

### Chat Example

```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"query": "What is RAG?", "top_k": 5}'
```

## Project Structure

```
rag-pipeline/
├── backend/
│   ├── app/
│   │   ├── api/          # FastAPI routes & dependencies
│   │   ├── core/         # RAG engine, embeddings, LLM, MongoDB
│   │   ├── services/     # Retrieval, monitoring, evaluation
│   │   ├── tests/        # Unit & integration tests
│   │   ├── utils/        # Logger, helpers
│   │   ├── config.py     # Pydantic settings
│   │   ├── schemas.py    # API contracts
│   │   └── main.py       # FastAPI app entry
│   ├── scripts/          # Database seeding
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   ├── components/   # React UI components
│   │   ├── services/     # API client
│   │   └── types/        # TypeScript definitions
│   └── Dockerfile
├── evaluation/           # RAGAS evaluation data & runner
├── .github/workflows/    # CI/CD pipelines
├── docker-compose.yml    # Full-stack orchestration
└── README.md
```

## Testing

```bash
# Backend tests
cd backend
pytest app/tests/ -v --cov=app

# Frontend build check
cd frontend
npm run build
```

## Technology Stack

| Layer | Technology |
|-------|-----------|
| Backend | Python 3.11, FastAPI, direct OpenAI client |
| Frontend | React 18, TypeScript |
| Database | MongoDB 7.0 + Vector Search |
| LLM | OpenAI GPT-3.5-turbo |
| Embeddings | sentence-transformers/all-MiniLM-L6-v2 |
| Evaluation | Deterministic baseline (RAGAS-compatible contract) |
| Observability | In-memory request metrics |
| CI/CD | GitHub Actions |
| Deployment | Docker Compose |

## Roadmap

- [x] **Phase 1**: MVP — Core RAG engine, FastAPI, React chat UI
- [x] **Phase 2 baseline**: Evaluation endpoint and deterministic quality metrics
- [ ] **Phase 3**: Production — Auth, caching, rate limiting, deployment

## License

MIT
