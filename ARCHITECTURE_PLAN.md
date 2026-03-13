# ARCHITECTURE_PLAN.md

## 1. Arquitectura General del Sistema

El sistema propuesto es una aplicación cliente-servidor orientada a microservicios o servicios modulares. El backend se desarrollará en **FastAPI** (Python), proveyendo APIs RESTful estandarizadas en conformidad con las mejores prácticas establecidas en el skill local `api-design-principles`.

El corazón del sistema será un motor RAG Híbrido que acoplará una capa de _Full-text Search_ y _Vector Search_, combinadas funcionalmente mediante **Reciprocal Rank Fusion (RRF)** y refinadas con un pipeline **Cross-Encoder** para alta precisión. Dicho motor, alimentará a un módulo LLM capaz de permutar fácilmente entre distintos backends gratuitos (como **OpenRouter** o **Groq**) garantizando contexto certero con citas obligadas.

## 2. Estructura de Carpetas del Proyecto

```text
/
├── backend/                    # Backend FastAPI + RAG
│   ├── app/
│   │   ├── api/
│   │   │   ├── v1/
│   │   │   └── router.py
│   │   ├── core/
│   │   ├── models/
│   │   ├── rag/                # Motor RAG Híbrido (Indexer, Retriever, Ranker, Generator)
│   │   └── services/
│   ├── data/
│   ├── tests/
│   ├── requirements.txt
│   └── .env.example
├── frontend/                   # Frontend React + Vite
│   ├── public/                 # Assets estáticos
│   ├── src/
│   │   ├── api/                # Clientes Fetch y Server-Sent Events (SSE) para el backend
│   │   ├── components/         # Componentes UI (Chat, Sidebar, SourcesDrawer)
│   │   ├── hooks/              # Custom hooks (e.g. useChatStream)
│   │   ├── store/              # Manejo de estado global local (Zustand o Context API)
│   │   ├── utils/              # Parsers (Markdown) y funciones de formateo
│   │   ├── App.jsx             # Punto de entrada de la UI
│   │   └── main.jsx
│   ├── package.json
│   ├── tailwind.config.js
│   └── vite.config.js
├── examples/                   # Scripts/PoC (e.g. rag_documents_hybrid.py)
├── .agents/                    # Control de los Skills (git-commit, api-design-principles)
└── ARCHITECTURE_PLAN.md
```

## 3. Módulos Principales y Responsabilidades

- **API Module (`app/api`)**: Capa de abstracción superior de la REST API. Coordina la entrada HTTP, valida mediante dependencias y serializa la salida con control de errores explícitos HTTP.
- **RAG Retriever Engine**: Realiza recuperación híbrida veloz devolviendo un conjunto superpuesto de documentos basándose tanto en concordancia léxica como semántica.
- **RAG Ranker Engine**: Toma listas de prospectos crudas del _retriever_, estabiliza los scorings paralelos cruzados empleando la técnica RRF y finalmente descarta irrelevantes mediante un _score_ predictivo dictado por re-ranking ML (`cross-encoder/ms-marco-MiniLM-L-6-v2`).
- **LLM Generator Manager**: Encapsula y gestiona la sesión con la dependencia remota instanciada de `openai`. Inyecta el "User Context" dinámico iterando la cadena obtenida tras el re-ranking, formateándolos de manera canónica (`[id]: <text>`).

## 4. Flujo del Pipeline RAG

1. **Ingesta y Procesamiento (Offline)**:
   - Lectura / Extracción desde un repositorio textual.
   - Generación controlada de _Chunks_ solapados. Para cada uno se invoca al modelo de embeddings y se preserva el ID único y metadata en paralelo a un índice ligero invertido.
2. **Ciclo de Inferencia RAG (Online)**:
   - **Trigger**: Recepción de la _query_ vía el endpoint Chat de la API (`user_question`).
   - **Dual Search**: Fetch asíncrono sobre el modelo textual (`full_text_search`) y el índice de vectores (`vector_search`).
   - **Cross-Analysis**: Transformación RRF para agrupar ambos conjuntos evitando el favoritismo absoluto de una técnica aislada.
   - **Rerank**: Inyección del subconjunto ordenado RRF para predicción cruzada y precisión terminal; entrega el top-$K$ definido de elementos con máximo soporte lógico al prompt.
   - **Generación Final**: Incorporación de este top-$K$ como variables dentro del template restrictivo en el context del Chat, delegando al modelo (`MODEL_NAME`) instruido para citar orígenes (`[]`). Consecución de su respuesta nativa e inmediata transferencia al usuario.

## 5. APIs del Backend

Basándose estricamente en `api-design-principles` del proyecto:

- **Estandarización y Paginación:** Respuestas paginadas controladas implementando una estructura consistente con `items`, `total`, `page` y `page_size`. Las validaciones (status 422, 404, etc.) usan modelado de `ErrorResponse` y `ValidationErrorDetail`.

**Endpoints Críticos:**

- `POST /api/v1/chat/messages`: Principal canal conversacional. Procesa la pregunta invocando RAG al vuelo y retornando respuesta + lista de fuentes extraídas.
- `GET /api/v1/documents`: Visión total paginada de todos los fragmentos ingestados al sistema listos para ser usados en prompts.
- `POST /api/v1/documents/ingest`: Expuesto explícitamente sin exponer la lógica interna asíncrona permitiendo recargas y revalidación de índices sin reiniciar servicios.

## 6. Arquitectura del Frontend

El frontend será una Single Page Application (SPA) construida con **React** y **Vite**. Esta combinación ofrece una experiencia de desarrollo relámpago y un bundle optimizado para un chatbot dinámico que no requiere Server-Side Rendering (SSR) pesado (como Next.js), dado que nuestra prioridad es la fluidez del estado del cliente y la SPA estática consumiendo la API.

- **Stack Tecnológico:** React 18+, Vite, TailwindCSS (para implementar la estética premium en escala de grises diseñada con el MCP Stitch).
- **Comunicación con la API:** 
  - Consultas estandarizadas (historial, lista de fuentes estáticas) vía Fetch API nativa.
  - **Streaming de respuestas:** Uso de **Server-Sent Events (SSE)**. FastAPI enviará un `StreamingResponse` asíncrono y el frontend lo consumirá fragmento a fragmento para dar la sensación visual de "escribiendo" en tiempo real.
- **Flujo de Mensajes del Chat:** 
  1. El usuario envía una consulta; esta se dibuja "optimísticamente" en la UI.
  2. Un custom hook (`useChatStream`) gestiona la conexión HTTP hacia el backend.
  3. El primer payload enviado por el backend traerá la metadata de las **Fuentes Recuperadas** (RAG), iluminando inmediatamente el panel lateral ("Sources Drawer").
  4. Los eventos SSE subsiguientes inyectan progresivamente los tokens de texto del LLM.
  5. Al recibir la señal de finalización, se activa el formato final de purga (Markdown renderizado completo) y botones de "Copiar Respuesta" o "Regenerar".

## 7. Servicios Externos Recomendados

- **Modelos Generadores Base y Embeddings**: Migrar la PoC original hacia entornos que ofrezcan acceso gratuito a LLMs potentes (como **Groq** para inferencia ultra rápida o **OpenRouter** para acceder a una amplia variedad de modelos open-source gratuitos como Llama 3 o Mistral). Para embeddings, se pueden utilizar modelos de Hugging Face a través de APIs gratuitas.
- **Vector Database (VDB)**: Reemplazar el escaneo y cálculos algebraicos _brute-force_ O(N) de `cosine_similarity` que asfixian Python nativamente por un VDB open-source y gratuito, como **Qdrant** (local/free tier), **ChromaDB** (embebido) o **pgvector** (sobre un PostgreSQL existente).
- **Observability**: Soluciones open-source o con tiers gratuitos generosos para el rastreo y telemetría de latencias.

## 8. Estrategia de Despliegue y Reglas Rigurosas

- **Pipeline de Contenedores**: Despliegue empaquetado como imágenes Docker independientes (una de Nginx/Vite para frontend y otra de FastAPI/Uvicorn para backend), orquestables mediante Docker Compose.
- **Convenciones del Repositorio (Git Commit Standard)**:
  Para todo avance que acompañe esta arquitectura, el equipo y la CI respetarán imperativamente la convención de `git-commit` detallada (e.g. `feat[api]: introduce RRF functionality` o `feat[ui]: add streaming hook`). 
- **Ciclo de Vida del Software**: Enfoque de CI donde correrán test automatizados tanto en la API en crudo como en los tests de componentes React antes de realizar cualquier merge al entorno principal.
