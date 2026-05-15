import os
import tempfile
from dotenv import load_dotenv
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import PromptTemplate

load_dotenv()

class RAGChatbot:
    def __init__(self):
        # Embedding local multilingüe (funciona bien en español)
        self.embeddings = HuggingFaceEmbeddings(
            model_name="intfloat/multilingual-e5-small",
            model_kwargs={'device': 'cpu'},
            encode_kwargs={'normalize_embeddings': True}
        )
        self.llm = ChatGoogleGenerativeAI(
            model="gemini-2.5-flash-lite",
            temperature=0.2,
            google_api_key=os.getenv("GOOGLE_API_KEY"),
            convert_system_message_to_human=True
        )
        self.vectorstore = None
        self.historial = []
        
        self.prompt_template = PromptTemplate(
            input_variables=["contexto", "historial", "pregunta"],
            template="""
Eres un asistente experto. Responde basándote ESTRICTAMENTE en el CONTEXTO proporcionado.

CONTEXTO:
{contexto}

HISTORIAL:
{historial}

PREGUNTA: {pregunta}

REGLAS:
- Si la respuesta NO está en el CONTEXTO, responde solo: "No encontré esa información en el documento."
- NO inventes ni uses conocimiento externo.
- Responde en español, de forma concisa.

RESPUESTA:
"""
        )

    def cargar_pdf(self, pdf_file):
        with tempfile.NamedTemporaryFile(delete=False, suffix='.pdf') as tmp:
            tmp.write(pdf_file.getvalue())
            tmp_path = tmp.name
        try:
            loader = PyPDFLoader(tmp_path)
            documentos = loader.load()
            if not documentos:
                return False, "❌ No se pudo leer el PDF."
            
            splitter = RecursiveCharacterTextSplitter(
                chunk_size=1200,
                chunk_overlap=250,
                separators=["\n\n", "\n", ". ", " ", ""],
                length_function=len
            )
            fragmentos = splitter.split_documents(documentos)
            
            # Añadir metadatos de página aproximados
            for i, frag in enumerate(fragmentos):
                if "page" not in frag.metadata:
                    frag.metadata["page"] = (i * len(documentos)) // len(fragmentos) + 1
            
            self.vectorstore = FAISS.from_documents(fragmentos, self.embeddings)
            self.historial = []
            
            print(f"✅ PDF cargado: {len(fragmentos)} fragmentos")
            return True, f"✅ PDF cargado. {len(fragmentos)} fragmentos listos."
        except Exception as e:
            return False, f"❌ Error al cargar PDF: {str(e)}"
        finally:
            os.unlink(tmp_path)

    def hacer_pregunta(self, pregunta):
        if not self.vectorstore:
            return None, "⚠️ Primero carga un PDF."
        
        # Recuperar más candidatos (k=10)
        docs_con_scores = self.vectorstore.similarity_search_with_score(pregunta, k=10)
        
        # Umbral más suave (1.3 en lugar de 1.1) para no descartar fragmentos relevantes
        UMBRAL = 1.3
        docs_filtrados = [(doc, score) for doc, score in docs_con_scores if score < UMBRAL]
        
        if not docs_filtrados:
            # Fallback: tomar los 5 primeros aunque tengan score alto
            docs = [doc for doc, _ in docs_con_scores[:5]]
        else:
            # Tomar hasta 5 fragmentos (antes 3) para dar más contexto a Gemini
            docs = [doc for doc, _ in docs_filtrados[:5]]
        
        # Depuración en consola (útil para ver qué fragmentos se usan)
        print(f"\nPregunta: {pregunta}")
        print(f"Umbral: {UMBRAL} | Fragmentos recuperados: {len(docs)}")
        for i, doc in enumerate(docs):
            print(f"  {i+1}: {doc.page_content[:80]}...")
        
        # Construir contexto con indicación de página
        contexto = ""
        for i, doc in enumerate(docs):
            pagina = doc.metadata.get("page", "?")
            contexto += f"\n[Página {pagina}]\n{doc.page_content}\n"
        
        historial_texto = ""
        for turno in self.historial[-4:]:
            historial_texto += f"Usuario: {turno['pregunta']}\nAsistente: {turno['respuesta']}\n"
        
        prompt = self.prompt_template.format(
            contexto=contexto,
            historial=historial_texto,
            pregunta=pregunta
        )
        
        try:
            respuesta = self.llm.invoke(prompt)
            respuesta_texto = respuesta.content
        except Exception as e:
            return None, f"❌ Error con Gemini: {str(e)}"
        
        self.historial.append({"pregunta": pregunta, "respuesta": respuesta_texto})
        return respuesta_texto, docs

    def limpiar_memoria(self):
        self.historial = []
        return True