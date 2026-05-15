# 🤖 Asistente RAG con Gemini y Memoria Conversacional

**Línea 4: Ingeniería de IA, Agentes y Multimodalidad**  
*Proyecto académico – M503*

---

## 📝 Descripción

Este proyecto implementa un **chatbot inteligente** que responde preguntas sobre documentos PDF utilizando la técnica **RAG (Retrieval-Augmented Generation)**.  
El sistema:

- Extrae el texto del PDF y lo divide en fragmentos.
- Genera **embeddings** semánticos con `intfloat/multilingual-e5-small` (local).
- Almacena los vectores en **FAISS** para búsqueda por similitud.
- Recupera los fragmentos más relevantes a la pregunta del usuario.
- Los combina con el **historial de conversación** y los envía a **Gemini 2.5 Flash Lite** (API gratuita).
- La respuesta se muestra junto con las fuentes (fragmentos del PDF).

Incluye **memoria conversacional** (últimos 4 intercambios) para mantener el contexto.

---

## ✨ Características

- Carga de PDF desde la interfaz web (Streamlit).
- Indexado automático del documento.
- Preguntas en lenguaje natural con respuestas precisas.
- Visualización de los fragmentos usados (fuentes).
- Memoria de la conversación dentro de la misma sesión.
- Botón para limpiar historial o recargar el PDF.
- Compatible con PDFs de texto (generados por LaTeX, Word, etc.).

---

## 🛠️ Stack tecnológico

| Componente           | Tecnología                                              |
|----------------------|---------------------------------------------------------|
| Frontend             | Streamlit                                               |
| Backend              | Python 3.10+                                            |
| Extracción de PDF    | PyPDFLoader (LangChain)                                 |
| Fragmentación        | RecursiveCharacterTextSplitter                          |
| Embeddings           | `intfloat/multilingual-e5-small` (local, vía sentence-transformers) |
| Vector store         | FAISS                                                   |
| LLM                  | Google Gemini 2.5 Flash Lite (API)                      |
| Memoria              | Lista de Python (últimos 4 turnos)                      |
| Orquestación         | LangChain                                               |

---

## 📋 Requisitos previos

- Python 3.10 o superior.
- Cuenta de Google para obtener la API key de Gemini.
- Conexión a Internet (para la API de Gemini y descarga inicial del embedding).
- Al menos 4 GB de RAM (recomendado).

---

## 🚀 Instalación y ejecución

### 1. Clonar el repositorio
```bash
git clone https://github.com/tu-usuario/linea4-rag-chatbot.git
cd linea4-rag-chatbot

2. Crear entorno virtual (recomendado)
python -m venv venv
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

3. Instalar dependencias
pip install -r requirements.txt

4. Configurar API key de Gemini
Ve a Google AI Studio.

Inicia sesión con tu cuenta de Google.

Haz clic en "Create API Key".

Copia la clave.

Crea un archivo .env en la raíz del proyecto con:
GOOGLE_API_KEY=tu_clave_aqui

5. Ejecutar la aplicación
streamlit run src/app.py
Se abrirá automáticamente http://localhost:8501 en tu navegador.

🖥️ Uso
1. el panel izquierdo, haz clic en "Carga un PDF" y selecciona un documento (máx 200 páginas).
2.Espera a que el sistema indexe el archivo (verás el número de fragmentos).
3.En el área de chat, escribe tu pregunta y presiona Enter.
4.l asistente responderá basándose únicamente en el contenido del PDF.
5.Expande "Ver fuentes" para ver los fragmentos usados.
6.Usa "Limpiar conversación" para reiniciar el historial.

Ejemplos de preguntas
"¿De qué trata este documento?"

"¿Cuál es el objetivo principal según la página 2?"

"Resume la sección sobre [tema]."

"¿Qué cursos debo tomar para la línea 4?" (si es el PDF del proyecto)

📁 Estructura del proyecto
linea4-rag-chatbot/
├── README.md
├── requirements.txt
├── .env (no subir a GitHub)
├── .gitignore
├── docs/
│   ├── roadmap.md
│   └── arquitectura.md
├── src/
│   ├── app.py               # Interfaz Streamlit
│   └── rag_chain.py         # Lógica RAG (embeddings, búsqueda, Gemini)
├── evidencia/
│   ├── cursos_base/         # Certificados de cursos obligatorios
│   ├── cursos_especializacion/  # Certificados de cursos de línea 4
│   └── chats_ia/            # Capturas de conversaciones con IA
├── demo/
│   └── video.mp4            # Demo en video (2-3 min)
└── notebooks/               # (Opcional) Pruebas Jupyter

📚 Documentación adicional
Roadmap formativo (cursos completados)

Arquitectura del sistema

🎥 Demo
Enlace a video demostrativo (YouTube o archivo)

🤝 Contribuciones
Este proyecto fue desarrollado como trabajo académico para la Línea 4 del curso M503.
No se aceptan contribuciones externas, pero puedes hacer fork para tu propio aprendizaje..

✍️ Autor
Tu Nombre – [tucorreo@ejemplo.com] – GitHub

🙏 Agradecimientos
Google por Gemini API.

LangChain, FAISS, HuggingFace y Streamlit por las librerías.

Profesor del curso M503 por la guía.
