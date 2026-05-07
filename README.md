<p align="center">
  <img src="frontend/public/logo.png" alt="NEXUS Logo" width="160" />
</p>

<h1 align="center">NEXUS — Grounded RAG Chat</h1>

<p align="center">
  <em>API-driven RAG chatbot that answers <strong>only from your documents</strong> — with auditable citations, hybrid search, and streaming responses.</em>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.11+-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python" />
  <img src="https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white" alt="FastAPI" />
  <img src="https://img.shields.io/badge/React_19-61DAFB?style=for-the-badge&logo=react&logoColor=black" alt="React" />
  <img src="https://img.shields.io/badge/Vite-646CFF?style=for-the-badge&logo=vite&logoColor=white" alt="Vite" />
  <img src="https://img.shields.io/badge/TailwindCSS_v4-06B6D4?style=for-the-badge&logo=tailwindcss&logoColor=white" alt="TailwindCSS" />
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Groq-F55036?style=for-the-badge&logo=groq&logoColor=white" alt="Groq" />
  <img src="https://img.shields.io/badge/OpenRouter-6366F1?style=for-the-badge&logoColor=white" alt="OpenRouter" />
  <img src="https://img.shields.io/badge/VoyageAI-0EA5E9?style=for-the-badge&logoColor=white" alt="VoyageAI" />
  <img src="https://img.shields.io/badge/Zustand-443E38?style=for-the-badge&logoColor=white" alt="Zustand" />
  <img src="https://img.shields.io/badge/Vercel-000000?style=for-the-badge&logo=vercel&logoColor=white" alt="Vercel" />
</p>

---

## Why this exists

Most RAG demos do a single vector search and call it a day. NEXUS combines **lexical (BM25-like) + vector search** fused through **Reciprocal Rank Fusion (RRF)** and refined with **VoyageAI reranking**, so the LLM sees only the most relevant chunks — not noise. Every answer is grounded, cited, and debuggable.

## Architecture

```
┌──────────────┐     SSE Stream      ┌──────────────────────────────┐
│   Frontend   │ ◄────────────────── │         Backend (FastAPI)     │
│  React+Vite  │ ──── REST API ────► │                              │
│  TailwindCSS │                     │  ┌────────────────────────┐  │
└──────────────┘                     │  │     RAG Pipeline        │  │
                                     │  │                         │  │
                                     │  │  Parsers ──► Chunking   │  │
                                     │  │     │                    │  │
                                     │  │     ├─► Lexical Search  │  │
                                     │  │     │         │         │  │
                                     │  │     └─► Vector Search   │  │
                                     │  │               │         │  │
                                     │  │          RRF Fusion     │  │
                                     │  │               │         │  │
                                     │  │      VoyageAI Rerank    │  │
                                     │  │          API            │  │
                                     │  │               │         │  │
                                     │  │          LLM Context    │  │
                                     │  └────────────────────────┘  │
                                     │                              │
                                     │  External APIs:              │
                                     │  Groq / OpenRouter (LLM)     │
                                     │  VoyageAI (embeddings+rerank)│
                                     └──────────────────────────────┘
```

## Features

- **Hybrid search** — lexical (token overlap with cosine normalization) + vector (cosine similarity via VoyageAI embeddings), fused with Reciprocal Rank Fusion
- **Reranking API** — VoyageAI `rerank-2-lite` re-scores the top candidates for precision
- **Streaming SSE** — the LLM response streams token-by-token to the frontend
- **Grounded citations** — every answer includes `[1]`, `[2]` references to source chunks with file name, page number, and snippet
- **Support level** — each answer is classified as `supported`, `partial`, or `not_supported`
- **Retrieval debug panel** — inspect lexical, vector, RRF, and rerank scores per chunk
- **Multi-provider LLM** — swap between Groq, OpenRouter, or heuristic fallback (no API key needed)
- **Multi-format ingestion** — PDF (PyMuPDF + pypdf fallback), DOCX, TXT, Markdown
- **Prompt-aware chunking** — detects numbered prompts/sections in documents and boosts retrieval for them
- **Dark theme UI** — responsive SPA with chat history, model selector, and document management

## Quick Start

### Prerequisites

- Python 3.11+
- Node.js 18+
- API keys (free tiers available):
  - **Groq** ([console.groq.com](https://console.groq.com)) — fast LLM inference
  - **OpenRouter** ([openrouter.ai/keys](https://openrouter.ai/keys)) — alternative LLM access
  - **VoyageAI** ([voyageai.com](https://www.voyageai.com)) — embeddings + reranking

### Backend

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate     # Windows
# source .venv/bin/activate  # macOS/Linux

pip install -r requirements.txt
cp .env.example .env       # edit with your API keys
uvicorn app.main:app --reload
```

API docs available at `http://localhost:8000/docs`

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173`

### Deployment target

The frontend is intended to deploy to **Vercel** as a Vite app.

| Piece | Deployment note |
|-------|-----------------|
| Frontend | Deploy `frontend/` to Vercel. Configure `VITE_API_BASE_URL` with the public backend URL ending in `/api/v1`. |
| Backend | FastAPI still needs a public API host. Vercel can consume it, but the current backend is not packaged as a Vercel serverless function. |
| Secrets | Keep API keys in environment variables only. Never commit `.env`. |

### First Query

1. Click **Add Sources** → upload a PDF, DOCX, or text file
2. Click **Create Ingestion** — the backend chunks, embeds, and indexes it
3. Select the document in the Sources panel
4. Ask a question — the answer will include citations to the source chunks

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| `GET` | `/health` | Backend health check |
| `POST` | `/api/v1/files` | Upload one or more files |
| `GET` | `/api/v1/documents` | List indexed documents, paginated with `page` and `page_size` |
| `DELETE` | `/api/v1/documents/{document_id}` | Delete a document and its chunks |
| `POST` | `/api/v1/ingestions` | Start chunking + indexing for uploaded files |
| `GET` | `/api/v1/ingestions/{job_id}` | Check ingestion job status |
| `GET` | `/api/v1/chats` | List saved chat sessions |
| `GET` | `/api/v1/chats/{chat_id}/messages` | List messages for a chat |
| `DELETE` | `/api/v1/chats/{chat_id}` | Delete a chat session and its messages |
| `POST` | `/api/v1/chat/messages/stream` | Send a question and receive an SSE stream with retrieval metadata, tokens, and final answer |
| `POST` | `/api/v1/chat/retrieval-debug` | Inspect retrieval pipeline without calling LLM |

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | FastAPI + Uvicorn |
| Frontend | React 19 + Vite + TailwindCSS v4 |
| State | Zustand |
| LLM | Groq / OpenRouter (OpenAI-compatible) |
| Embeddings | VoyageAI `voyage-3-lite` |
| Reranking | VoyageAI `rerank-2-lite` |
| PDF Parsing | PyMuPDF (primary) + pypdf (fallback) |
| Storage | Local filesystem + JSON repository |
| Frontend deployment | Vercel |

## Project structure

```
backend/
  .env.example          # environment template; real .env stays local/ignored
  requirements.txt      # Python backend dependencies
  app/
    api/router.py        # /api/v1 router composition
    api/v1/endpoints/    # chat, documents, files, ingestions
    core/                # config, error helpers
    models/              # Pydantic schemas
    rag/                 # chunking, fusion, parsers, retrieval, text utils
    services/            # chat, documents, embedding, ingestion, llm, rerank, repository, storage
  tests/                 # unit tests for RAG pipeline
  data/                  # uploaded files + processed chunks (gitignored)

frontend/
  package.json
  vite.config.js
  public/               # static assets
  src/
    api/                 # REST client + SSE streaming
    components/          # ChatArea, Sidebar, SourcesDrawer, etc.
    hooks/               # useChatStream
    store/               # Zustand chat store
    App.jsx              # UI composition
    main.jsx             # React entrypoint
```

## License

MIT
