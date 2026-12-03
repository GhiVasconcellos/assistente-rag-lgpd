import streamlit as st
from rag_core import consultar_rag, garantir_base_indexada, TOP_K, SIMILARITY_THRESHOLD

st.set_page_config(
    page_title="Assistente RAG - LGPD",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# CSS personalizado para visual dark mode moderno com detalhes em azul/ciano
st.markdown("""
<style>
    .stApp {
        background: radial-gradient(circle at top right, #0f2942 0%, #0B1120 45%, #070b14 100%);
    }
    .hero-box {
        background: linear-gradient(135deg, rgba(14, 165, 233, 0.14) 0%, rgba(6, 182, 212, 0.05) 100%);
        border: 1px solid rgba(56, 189, 248, 0.30);
        border-radius: 16px;
        padding: 1.5rem 1.8rem;
        margin-bottom: 1.5rem;
        box-shadow: 0 8px 30px rgba(0, 0, 0, 0.35);
    }
    .hero-badge {
        display: inline-block;
        background: rgba(6, 182, 212, 0.18);
        color: #38BDF8;
        border: 1px solid rgba(56, 189, 248, 0.4);
        border-radius: 999px;
        padding: 0.2rem 0.85rem;
        font-size: 0.78rem;
        font-weight: 600;
        letter-spacing: 0.04em;
        margin-bottom: 0.6rem;
    }
    .hero-title {
        font-size: 2rem;
        font-weight: 800;
        background: linear-gradient(90deg, #F8FAFC 0%, #38BDF8 55%, #22D3EE 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin: 0 0 0.4rem 0;
    }
    .hero-subtitle {
        color: #94A3B8;
        font-size: 1rem;
        margin: 0;
    }
    .stTextInput > div > div > input {
        background-color: #111827 !important;
        border: 1px solid rgba(56, 189, 248, 0.35) !important;
        border-radius: 12px !important;
        color: #F8FAFC !important;
        padding: 0.75rem 1rem !important;
        font-size: 1rem !important;
    }
    .stTextInput > div > div > input:focus {
        border-color: #22D3EE !important;
        box-shadow: 0 0 0 2px rgba(34, 211, 238, 0.25) !important;
    }
    div.stButton > button[kind="primary"] {
        background: linear-gradient(90deg, #0284C7 0%, #06B6D4 100%) !important;
        color: #FFFFFF !important;
        border: none !important;
        border-radius: 12px !important;
        font-weight: 700 !important;
        padding: 0.6rem 1.4rem !important;
        box-shadow: 0 4px 16px rgba(6, 182, 212, 0.35) !important;
        transition: all 0.2s ease !important;
    }
    div.stButton > button[kind="primary"]:hover {
        transform: translateY(-1px);
        box-shadow: 0 6px 22px rgba(34, 211, 238, 0.5) !important;
    }
    .answer-card {
        background-color: #111827;
        border: 1px solid rgba(56, 189, 248, 0.25);
        border-left: 4px solid #06B6D4;
        border-radius: 14px;
        padding: 1.4rem 1.6rem;
        margin-top: 0.5rem;
        line-height: 1.65;
    }
</style>
""", unsafe_allow_html=True)

# Garante que a base vetorial está pronta
with st.spinner("Sincronizando base vetorial da LGPD..."):
    garantir_base_indexada()

# Barra lateral com contexto e perguntas rápidas
with st.sidebar:
    st.markdown("### 🛡️ Arquitetura RAG")
    st.caption("Consulta fundamentada exclusivamente na legislação brasileira e guias oficiais da ANPD.")
    
    st.divider()
    st.markdown("**⚙️ Parâmetros do Pipeline**")
    col1, col2 = st.columns(2)
    col1.metric("Top-K", f"{TOP_K} trechos")
    col2.metric("Limiar", f"{SIMILARITY_THRESHOLD:.2f}")
    
    st.divider()
    st.markdown("**💡 Sugestões de Consulta**")
    sugestoes = [
        "O que são dados pessoais e dados sensíveis?",
        "Quais são as bases legais para tratamento de dados?",
        "Quais são os direitos do titular dos dados na LGPD?",
        "Quando é obrigatório indicar um Encarregado (DPO)?"
    ]
    for idx, sug in enumerate(sugestoes):
        if st.button(sug, key=f"sug_{idx}", use_container_width=True):
            st.session_state["pergunta_selecionada"] = sug

# Cabeçalho principal
st.markdown("""
<div class="hero-box">
    <div class="hero-badge">SISTEMA DE RECUPERAÇÃO E GERAÇÃO • LGPD & ANPD</div>
    <h1 class="hero-title">Assistente Jurídico Inteligente — LGPD</h1>
    <p class="hero-subtitle">Respostas auditáveis, com rastreabilidade de fonte, página e bloqueio automático contra alucinações.</p>
</div>
""", unsafe_allow_html=True)

# Campo de busca
valor_inicial = st.session_state.get("pergunta_selecionada", "")
pergunta = st.text_input(
    "Digite sua dúvida sobre a LGPD:",
    value=valor_inicial,
    placeholder="Ex.: Quais são os princípios previstos no Art. 6º da LGPD?"
)

col_btn, col_info = st.columns([1, 3])
with col_btn:
    consultar = st.button("🔍 Consultar Acervo", type="primary", use_container_width=True)

if consultar or (valor_inicial and pergunta == valor_inicial):
    if "pergunta_selecionada" in st.session_state:
        del st.session_state["pergunta_selecionada"]

    if not pergunta.strip():
        st.warning("Digite uma pergunta antes de consultar o acervo.")
    else:
        with st.spinner("Buscando evidências nos documentos oficiais e gerando resposta..."):
            try:
                resultado = consultar_rag(pergunta)
                
                st.divider()
                m1, m2, m3 = st.columns(3)
                m1.metric("Status da Verificação", "Fundamentada" if not resultado["recusou"] else "Fora do Escopo")
                m2.metric("Maior Similaridade", f"{resultado['maior_similaridade']:.2%}")
                m3.metric("Trechos Aprovados", len(resultado["trechos"]))

                aba_resposta, aba_fontes = st.tabs(["📄 Resposta Fundamentada", f"📚 Fontes e Evidências ({len(resultado['trechos'])})"])

                with aba_resposta:
                    if resultado["recusou"]:
                        st.warning(resultado["resposta"])
                    else:
                        st.markdown(f'<div class="answer-card">{resultado["resposta"]}</div>', unsafe_allow_html=True)

                with aba_fontes:
                    if not resultado["trechos"]:
                        st.info("Nenhum trecho atingiu o limiar mínimo de similaridade para esta pergunta.")
                    else:
                        for i, t in enumerate(resultado["trechos"], start=1):
                            with st.expander(f"Trecho {i} • {t['fonte']} (Página {t['pagina']}) — Similaridade: {t['similaridade']:.2%}"):
                                st.write(t["texto"])

            except Exception as e:
                st.error(f"Erro ao processar consulta: {e}")