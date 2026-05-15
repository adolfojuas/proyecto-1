import streamlit as st
from rag_chain import RAGChatbot
import os

st.set_page_config(page_title="Chatbot RAG con Gemini", layout="wide")

st.title("🤖 Asistente RAG con Gemini y Memoria")
st.markdown("---")

# Inicializar estado
if "chatbot" not in st.session_state:
    st.session_state.chatbot = RAGChatbot()
if "mensajes" not in st.session_state:
    st.session_state.mensajes = []
if "pdf_cargado" not in st.session_state:
    st.session_state.pdf_cargado = False
if "nombre_pdf" not in st.session_state:
    st.session_state.nombre_pdf = ""

with st.sidebar:
    st.header("⚙️ Configuración")
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key:
        st.error("❌ No se encontró GOOGLE_API_KEY")
    else:
        st.success("✅ API key de Gemini cargada")
    
    st.markdown("---")
    
    # Cargar nuevo PDF
    pdf_file = st.file_uploader("📄 Carga un PDF", type=["pdf"], key="pdf_uploader")
    
    # Detectar cambio de PDF (si se sube uno nuevo y es diferente al actual)
    if pdf_file is not None:
        if pdf_file.name != st.session_state.nombre_pdf:
            with st.spinner(f"Procesando '{pdf_file.name}'..."):
                success, msg = st.session_state.chatbot.cargar_pdf(pdf_file)
                if success:
                    st.session_state.pdf_cargado = True
                    st.session_state.nombre_pdf = pdf_file.name
                    st.session_state.mensajes = []  # limpiar chat
                    st.success(msg)
                    st.rerun()  # forzar actualización
                else:
                    st.error(msg)
                    st.session_state.pdf_cargado = False
                    st.session_state.nombre_pdf = ""
    
    # Mostrar PDF actual
    if st.session_state.pdf_cargado:
        st.info(f"📄 **PDF actual:** {st.session_state.nombre_pdf}")
        if st.button("🧹 Limpiar conversación"):
            st.session_state.chatbot.limpiar_memoria()
            st.session_state.mensajes = []
            st.rerun()
        
        if st.button("🔄 Recargar este PDF (re-indexar)"):
            # Forzar recarga del mismo PDF
            if pdf_file is not None:
                with st.spinner("Reindexando..."):
                    success, msg = st.session_state.chatbot.cargar_pdf(pdf_file)
                    if success:
                        st.session_state.mensajes = []
                        st.success("PDF recargado correctamente")
                        st.rerun()
                    else:
                        st.error(msg)
    else:
        st.info("👈 Carga un PDF para empezar")

# Mostrar historial de chat
for msg in st.session_state.mensajes:
    with st.chat_message(msg["rol"]):
        st.write(msg["contenido"])
        if "fuentes" in msg and msg["fuentes"]:
            with st.expander("📖 Ver fuentes"):
                for i, fuente in enumerate(msg["fuentes"][:2]):
                    try:
                        if hasattr(fuente, "page_content"):
                            texto = fuente.page_content
                        else:
                            texto = str(fuente)
                        st.caption(f"Fragmento {i+1}: {texto[:250]}...")
                    except:
                        st.caption(f"Fragmento {i+1}: [no se pudo mostrar]")

# Input para nueva pregunta
if st.session_state.pdf_cargado:
    pregunta = st.chat_input("Escribe tu pregunta sobre el PDF")
    if pregunta:
        st.session_state.mensajes.append({"rol": "user", "contenido": pregunta})
        with st.chat_message("user"):
            st.write(pregunta)
        
        with st.spinner("Buscando respuesta..."):
            respuesta, fuentes = st.session_state.chatbot.hacer_pregunta(pregunta)
        
        if respuesta:
            st.session_state.mensajes.append({
                "rol": "assistant",
                "contenido": respuesta,
                "fuentes": fuentes if fuentes else []
            })
            with st.chat_message("assistant"):
                st.write(respuesta)
                if fuentes:
                    with st.expander("📖 Ver fuentes"):
                        for i, fuente in enumerate(fuentes[:2]):
                            try:
                                if hasattr(fuente, "page_content"):
                                    texto = fuente.page_content
                                else:
                                    texto = str(fuente)
                                st.caption(f"Fuente {i+1}: {texto[:250]}...")
                            except:
                                st.caption(f"Fuente {i+1}: [no se pudo mostrar]")
        else:
            st.error(f"Error: {fuentes}")