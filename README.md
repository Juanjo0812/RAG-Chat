# NEXUS — Grounded RAG Chat

A fully local, API-driven RAG chatbot that answers questions **only from your uploaded documents**, with auditable citations, hybrid search, and streaming responses. Built to demonstrate precise retrieval-augmented generation — not to hallucinate.

## Why this exists

Most RAG demos do a single vector search and call it a day. NEXUS combines **lexical (BM25-like) + vector search** fused through **Reciprocal Rank Fusion (RRF)** and refined with a **cross-encoder reranker**, so the LLM sees only the most relevant chunks — not noise. Every answer is grounded, cited, and debuggable.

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
                                     │  │         Cross-Encoder   │  │
                                     │  │          (Reranking)    │  │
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
- **Cross-encoder reranking** — VoyageAI `rerank-2-lite` re-scores the top candidates for precision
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

### First Query

1. Click **Add Sources** → upload a PDF, DOCX, or text file
2. Click **Create Ingestion** — the backend chunks, embeds, and indexes it
3. Select the document in the Sources panel
4. Ask a question — the answer will include citations to the source chunks

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| `POST` | `/api/v1/files` | Upload one or more files |
| `POST` | `/api/v1/ingestions` | Start chunking + indexing for uploaded files |
| `GET` | `/api/v1/ingestions/{id}` | Check ingestion job status |
| `GET` | `/api/v1/documents` | List indexed documents (paginated) |
| `POST` | `/api/v1/chat/messages/stream` | Send a question, receive SSE stream with answer + citations |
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

## Project structure

```
backend/
  app/
    api/v1/endpoints/    # chat, documents, files, ingestions
    core/                # config, error helpers
    models/              # Pydantic schemas
    rag/                 # chunking, fusion, parsers, retrieval, text utils
    services/            # chat, documents, embedding, ingestion, llm, rerank, repository, storage
  tests/                 # unit tests for RAG pipeline
  data/                  # uploaded files + processed chunks (gitignored)

frontend/
  src/
    api/                 # REST client + SSE streaming
    components/          # ChatArea, Sidebar, SourcesDrawer, etc.
    hooks/               # useChatStream
    store/               # Zustand chat store
```

## License

MIT
