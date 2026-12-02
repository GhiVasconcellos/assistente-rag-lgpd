import streamlit as st
from rag_core import consultar_rag, garantir_base_indexada, TOP_K, SIMILARITY_THRESHOLD

st.set_page_config(page_title="Assistente RAG - LGPD", page_icon="🛡️", layout="wide")

@st.cache_resource(show_spinner="Indexando documentos oficiais da LGPD na nuvem...")
def inicializar_banco():
    garantir_base_indexada()
    return True

inicializar_banco()

st.title("🛡️ Assistente de Dúvidas sobre LGPD (RAG)")
st.markdown("Respostas fundamentadas exclusivamente na legislação brasileira e guias oficiais da ANPD.")

with st.sidebar:
    st.header("⚙️ Parâmetros de Busca")
    top_k = st.slider("Quantidade de trechos (Top-K)", min_value=1, max_value=10, value=TOP_K)
    limiar = st.slider("Limiar de Similaridade", min_value=0.0, max_value=1.0, value=SIMILARITY_THRESHOLD, step=0.05)
    st.info("Se nenhum trecho atingir o limiar acima, a aplicação recusa a resposta automaticamente sem chamar o LLM.")

pergunta = st.text_input("Digite sua dúvida sobre a LGPD:", placeholder="Ex: Quais são os direitos do titular dos dados?")

if st.button("Consultar Acervo") and pergunta:
    with st.spinner("Buscando evidências nos documentos..."):
        try:
            resultado = consultar_rag(pergunta, top_k=top_k, limiar=limiar)
            
            st.subheader("Resposta:")
            if resultado["recusou"]:
                st.warning(resultado["resposta"])
            else:
                st.success(resultado["resposta"])
            
            st.caption(f"Maior score de similaridade encontrado: {resultado['maior_similaridade']}")

            st.subheader("📄 Evidências Recuperadas (Trechos e Fontes)")
            if not resultado["trechos"]:
                st.write("Nenhum trecho atingiu o limiar de similaridade configurado.")
            else:
                for i, t in enumerate(resultado["trechos"], start=1):
                    with st.expander(f"Trecho {i} — {t['fonte']} (Pág. {t['pagina']}) | Similaridade: {t['similaridade']}"):
                        st.write(t["texto"])
                        
        except Exception as e:
            st.error(f"Erro ao processar consulta: {e}")