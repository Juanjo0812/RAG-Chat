# ARCHITECTURE_PLAN.md

## 1. Estado actual

NEXUS es una aplicación cliente-servidor con frontend **React + Vite** y backend **FastAPI**. El backend concentra la API, la lógica de servidor y el pipeline RAG; el frontend solo consume endpoints HTTP/SSE y mantiene estado de UI.

La decisión vigente de despliegue es:

| Parte | Estrategia |
|-------|------------|
| Frontend | Vercel, desde `frontend/` |
| Backend | API pública separada compatible con FastAPI/ASGI |
| Configuración frontend | `VITE_API_BASE_URL`, apuntando al backend con sufijo `/api/v1` |
| Secretos | Variables de entorno; `.env` local ignorado por Git |

## 2. Estructura real del proyecto

```text
/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   ├── router.py
│   │   │   └── v1/endpoints/
│   │   │       ├── chat.py
│   │   │       ├── documents.py
│   │   │       ├── files.py
│   │   │       └── ingestions.py
│   │   ├── core/
│   │   │   ├── config.py
│   │   │   └── errors.py
│   │   ├── models/
│   │   │   └── schemas.py
│   │   ├── rag/
│   │   │   ├── chunking.py
│   │   │   ├── fusion.py
│   │   │   ├── parsers.py
│   │   │   ├── retrieval.py
│   │   │   └── text.py
│   │   ├── services/
│   │   │   ├── chat.py
│   │   │   ├── dependencies.py
│   │   │   ├── documents.py
│   │   │   ├── embedding.py
│   │   │   ├── ingestion.py
│   │   │   ├── llm.py
│   │   │   ├── repository.py
│   │   │   ├── rerank.py
│   │   │   └── storage.py
│   │   └── main.py
│   ├── data/                  # archivos subidos + repositorio JSON local; ignorado
│   ├── tests/
│   ├── .env.example
│   └── requirements.txt
├── frontend/
│   ├── public/
│   ├── src/
│   │   ├── api/client.js
│   │   ├── components/
│   │   ├── hooks/useChatStream.js
│   │   ├── store/chatStore.js
│   │   ├── App.jsx
│   │   └── main.jsx
│   ├── package.json
│   └── vite.config.js
├── examples/
├── .agents/
├── AGENTS.md
└── README.md
```

## 3. Módulos y responsabilidades

| Módulo | Responsabilidad |
|--------|-----------------|
| `backend/app/api` | Route handlers FastAPI, versionado bajo `/api/v1`. |
| `backend/app/core` | Configuración, lectura de variables de entorno y helpers de errores HTTP. |
| `backend/app/models` | Schemas Pydantic para requests, responses y objetos persistidos. |
| `backend/app/rag` | Chunking, extracción, búsqueda léxica/vectorial, RRF y utilidades de texto. |
| `backend/app/services` | Casos de uso de chat, documentos, ingesta, LLM, embeddings, reranking, storage y repositorio. |
| `frontend/src/api` | Cliente REST + consumo de streaming SSE. |
| `frontend/src/store` | Estado global de UI/chat con Zustand. |
| `frontend/src/components` | Componentes presentacionales e interacción de usuario. |

## 4. Pipeline RAG real

1. **Upload:** `POST /api/v1/files` guarda archivos en `backend/data/raw`.
2. **Ingestion:** `POST /api/v1/ingestions` procesa documentos en background.
3. **Parsing:** `parsers.py` extrae texto desde PDF, DOCX, TXT o Markdown.
4. **Chunking:** `chunking.py` crea chunks con metadata.
5. **Embeddings:** `EmbeddingService` usa la API externa de VoyageAI (`/embeddings`).
6. **Retrieval:** `retrieval.py` combina búsqueda léxica y vectorial.
7. **Fusion:** `fusion.py` aplica Reciprocal Rank Fusion.
8. **Reranking:** `RerankService` usa la API externa de VoyageAI (`/rerank`).
9. **Generation:** `LLMService` usa Groq u OpenRouter vía API compatible con OpenAI.
10. **Streaming:** `ChatService` emite eventos SSE con metadata, tokens y respuesta final.

No se ejecutan modelos de lenguaje, embeddings ni reranking localmente en el backend productivo.

## 5. API real del backend

| Method | Path | Uso |
|--------|------|-----|
| `GET` | `/health` | Health check del backend. |
| `POST` | `/api/v1/files` | Subir uno o varios archivos. |
| `GET` | `/api/v1/documents` | Listar documentos paginados. |
| `DELETE` | `/api/v1/documents/{document_id}` | Eliminar documento, chunks y archivo original. |
| `POST` | `/api/v1/ingestions` | Crear job de ingesta para archivos subidos. |
| `GET` | `/api/v1/ingestions/{job_id}` | Consultar estado de ingesta. |
| `GET` | `/api/v1/chats` | Listar sesiones de chat. |
| `GET` | `/api/v1/chats/{chat_id}/messages` | Obtener mensajes de una sesión. |
| `DELETE` | `/api/v1/chats/{chat_id}` | Eliminar sesión y mensajes. |
| `POST` | `/api/v1/chat/messages/stream` | Enviar pregunta y recibir respuesta por SSE. |
| `POST` | `/api/v1/chat/retrieval-debug` | Inspeccionar recuperación sin llamar al LLM. |

## 6. Servicios externos

| Servicio | Uso |
|----------|-----|
| Groq | Generación LLM rápida. |
| OpenRouter | Generación LLM alternativa. |
| VoyageAI embeddings | Vectores para búsqueda semántica. |
| VoyageAI rerank | Reordenamiento semántico de chunks recuperados. |

## 7. Evolución pendiente

- Separar gradualmente `services` en capas de aplicación/dominio/infraestructura.
- Reemplazar `JsonRepository` por una base persistente cuando el volumen lo justifique.
- Definir hosting público del backend para que Vercel consuma una URL estable.
- Mantener documentación y endpoints sincronizados con el código real.
