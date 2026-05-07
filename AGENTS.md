REGLAS DEL PROYECTO

1. Uso de servicios de IA

No se deben ejecutar modelos de lenguaje ni modelos de embeddings localmente.

Todas las capacidades de IA deben consumirse mediante APIs externas.

Proveedores recomendados:

- OpenRouter
- Groq

2. Gestión de secretos

Nunca se deben almacenar claves API o tokens en el código.

Todas las credenciales deben cargarse desde variables de entorno usando un archivo `.env`.

3. Separación de responsabilidades

La arquitectura debe mantener una separación clara entre:

frontend → interfaz de usuario  
backend → API y lógica del servidor  
rag → pipeline de recuperación de información  
infra → configuración de despliegue e infraestructura

4. Backend y lógica del servidor

La lógica del backend debe implementarse mediante endpoints o route handlers.

El frontend no debe contener lógica de negocio ni lógica del servidor.

5. Arquitectura recomendada (no obligatoria)

El sistema debería seguir una arquitectura moderna para aplicaciones de IA:

Frontend:
React o Next.js para la interfaz del chatbot.

Backend:
Framework de Python como FastAPI u otra alternativa moderna.

Pipeline RAG:
Debe soportar:

- chunking
- embeddings
- búsqueda vectorial
- búsqueda por palabras clave (BM25)
- recuperación híbrida
- fusión de rankings (RRF)
- reranking con cross-encoder
- construcción de contexto para el LLM

6. Infraestructura

El despliegue inicial será en Vercel para el frontend.

El backend FastAPI debe exponerse como una API pública separada o adaptarse a un entorno compatible con ASGI/serverless.

El frontend debe consumir la API mediante `VITE_API_BASE_URL`.

La infraestructura de contenedores queda fuera de alcance por ahora.

7. Elección de servicios externos

La elección de bases de datos, motores de búsqueda o almacenamiento debe considerar:

- disponibilidad gratuita
- facilidad de despliegue en la nube
- compatibilidad con Vercel para el frontend
- compatibilidad con hosting gratuito o de bajo costo para el backend

8. Uso del contexto del repositorio

Antes de diseñar o implementar código, el agente debe revisar los archivos del repositorio que contienen guías y ejemplos:

skills/
examples/

Estos archivos deben usarse como referencia para la arquitectura y las buenas prácticas.
