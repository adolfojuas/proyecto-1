# Arquitectura del proyecto – RAG con memoria

## Diagrama

```mermaid
graph TD
    A[Usuario] -->|Carga PDF| B(Streamlit UI)
    B --> C[PyPDFLoader]
    C --> D[RecursiveCharacterTextSplitter<br/>chunk=1200, overlap=250]
    D --> E[Embeddings<br/>multilingual-e5-small]
    E --> F[(FAISS Vector Store)]
    
    A -->|Pregunta| B
    F -->|Búsqueda semántica<br/>k=10, umbral 1.3| G[Recuperar 5 fragmentos]
    G --> H[Construir prompt<br/>+ historial conversación]
    H --> I[Gemini 2.5 Flash Lite]
    I --> J[Respuesta + fragmentos]
    J --> B
    B --> A
    
    subgraph Memoria
        K[Historial en lista Python]
    end
    K --> H
    H --> K

 ## Componentes principales

1. **Streamlit (UI)**: Interfaz para cargar PDF, hacer preguntas y mostrar fuentes.
2. **PyPDFLoader**: Extrae texto plano del PDF.
3. **RecursiveCharacterTextSplitter**: Divide el texto en fragmentos de 1200 caracteres con solapamiento de 250.
4. **Embeddings (multilingual-e5-small)**: Convierte fragmentos a vectores (384 dimensiones).
5. **FAISS**: Índice vectorial para búsqueda por similitud coseno.
6. **Búsqueda**: Se recuperan 10 candidatos, se filtran por score < 1.3, se toman los 5 mejores.
7. **Memoria**: Lista de Python que almacena los últimos 4 intercambios (pregunta-respuesta).
8. **Gemini 2.5 Flash Lite**: Genera la respuesta usando exclusivamente el contexto proporcionado.

## Flujo de datos

- **Ingesta**: PDF → fragmentos → embeddings → FAISS.
- **Consulta**: pregunta → búsqueda en FAISS → selección de fragmentos → prompt (contexto+historial) → Gemini → respuesta.
- **Memoria**: Cada par (pregunta, respuesta) se guarda y se inyecta en el prompt siguiente.

## Decisiones clave

- **Embedding local** (no API) para evitar latencia y costos.
- **Umbral 1.3**: equilibrio entre precisión y recuperación.
- **5 fragmentos**: suficiente contexto sin saturar el LLM.
- **Prompt estricto**: fuerza a Gemini a no inventar respuestas.