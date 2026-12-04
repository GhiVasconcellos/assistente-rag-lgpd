import streamlit as st
from rag_core import consultar_rag, garantir_base_indexada, TOP_K, SIMILARITY_THRESHOLD

# Configuração da página
st.set_page_config(
    page_title="Assistente RAG - LGPD",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# CSS Customizado (Dark Mode Azul/Ciano)
st.markdown("""
<style>
    /* Fundo principal e tipografia */
    .stApp {
        background-color: #0B1120;
        color: #F8FAFC;
    }

    /* Cabeçalho Hero */
    .hero-card {
        background: linear-gradient(135deg, #0F2942 0%, #0B192C 60%, #083344 100%);
        border: 1px solid #164E63;
        border-radius: 16px;
        padding: 2rem 2.2rem;
        margin-bottom: 1.5rem;
        box-shadow: 0 10px 25px -5px rgba(0, 0, 0, 0.4);
    }
    .hero-badge {
        display: inline-block;
        background-color: rgba(6, 182, 212, 0.15);
        color: #22D3EE;
        border: 1px solid rgba(34, 211, 238, 0.35);
        border-radius: 999px;
        padding: 0.25rem 0.85rem;
        font-size: 0.75rem;
        font-weight: 600;
        letter-spacing: 0.05em;
        margin-bottom: 0.85rem;
    }
    .hero-title {
        font-size: 2.1rem;
        font-weight: 700;
        color: #38BDF8;
        margin: 0 0 0.4rem 0;
        line-height: 1.2;
    }
    .hero-subtitle {
        font-size: 0.98rem;
        color: #94A3B8;
        margin: 0;
    }

    /* Cartão de resposta */
    .answer-card {
        background-color: #0F172A;
        border: 1px solid #1E3A5F;
        border-left: 4px solid #06B6D4;
        border-radius: 12px;
        padding: 1.5rem 1.75rem;
        margin-top: 0.75rem;
        line-height: 1.65;
        color: #E2E8F0;
        font-size: 0.98rem;
    }

    /* Botão principal */
    div.stButton > button[kind="primary"] {
        background: linear-gradient(90deg, #0284C7 0%, #06B6D4 100%);
        color: #F8FAFC;
        border: none;
        border-radius: 10px;
        padding: 0.55rem 1.5rem;
        font-weight: 600;
        transition: all 0.2s ease;
    }
    div.stButton > button[kind="primary"]:hover {
        opacity: 0.92;
        box-shadow: 0 0 15px rgba(6, 182, 212, 0.4);
    }

    /* Botões de sugestão na sidebar */
    section[data-testid="stSidebar"] div.stButton > button {
        width: 100%;
        background-color: #1E293B;
        color: #E2E8F0;
        border: 1px solid #334155;
        border-radius: 10px;
        padding: 0.6rem 0.75rem;
        font-size: 0.85rem;
        text-align: center;
        transition: all 0.2s ease;
    }
    section[data-testid="stSidebar"] div.stButton > button:hover {
        border-color: #06B6D4;
        color: #22D3EE;
        background-color: #0F172A;
    }

    /* Campo de texto */
    .stTextInput > div > div > input {
        background-color: #111827;
        color: #F8FAFC;
        border: 1px solid #1E293B;
        border-radius: 10px;
        padding: 0.65rem 0.9rem;
    }
    .stTextInput > div > div > input:focus {
        border-color: #06B6D4;
        box-shadow: 0 0 0 1px #06B6D4;
    }
</style>
""", unsafe_allow_html=True)

# Cache do sistema na memória RAM (evita recarga do ChromaDB e embeddings a cada clique)
@st.cache_resource(show_spinner="Carregando base vetorial da LGPD na memória...")
def inicializar_sistema():
    garantir_base_indexada()
    return True

inicializar_sistema()

# Estado da sessão para sugestões clicáveis
if "pergunta_input" not in st.session_state:
    st.session_state["pergunta_input"] = ""

def selecionar_sugestao(texto):
    st.session_state["pergunta_input"] = texto

# Barra Lateral
with st.sidebar:
    st.markdown("### 🛡️ Arquitetura RAG")
    st.caption(
        "Consulta fundamentada exclusivamente na legislação brasileira e guias oficiais da ANPD."
    )
    st.divider()

    st.markdown("#### ⚙️ Parâmetros do Pipeline")
    col_k, col_lim = st.columns(2)
    with col_k:
        st.metric("Top-K", f"{TOP_K} trechos")
    with col_lim:
        st.metric("Limiar", f"{SIMILARITY_THRESHOLD:.2f}")

    with st.expander("Ajustar parâmetros avançados", expanded=False):
        top_k_usuario = st.slider(
            "Quantidade de trechos (Top-K)",
            min_value=1,
            max_value=15,
            value=TOP_K
        )
        limiar_usuario = st.slider(
            "Limiar de Similaridade",
            min_value=0.0,
            max_value=1.0,
            value=SIMILARITY_THRESHOLD,
            step=0.05
        )

    st.divider()
    st.markdown("#### 💡 Sugestões de Consulta")

    sugestoes = [
        "O que são dados pessoais e dados sensíveis?",
        "Quais são as bases legais para tratamento de dados?",
        "Quais são os direitos do titular dos dados na LGPD?",
        "Quando é obrigatório indicar um Encarregado (DPO)?"
    ]

    for idx, sugestao in enumerate(sugestoes):
        st.button(
            sugestao,
            key=f"sugestao_{idx}",
            on_click=selecionar_sugestao,
            args=(sugestao,)
        )

# Cabeçalho Principal
st.markdown("""
<div class="hero-card">
    <div class="hero-badge">SISTEMA DE RECUPERAÇÃO E GERAÇÃO • LGPD &amp; ANPD</div>
    <h1 class="hero-title">Assistente Jurídico Inteligente — LGPD</h1>
    <p class="hero-subtitle">
        Respostas auditáveis, com rastreabilidade de fonte, página e bloqueio automático contra alucinações.
    </p>
</div>
""", unsafe_allow_html=True)

# Área de Entrada
pergunta = st.text_input(
    "Digite sua dúvida sobre a LGPD:",
    key="pergunta_input",
    placeholder="Ex.: Quais são os princípios previstos no Art. 6º da LGPD?"
)

consultar = st.button("🔹 Consultar Acervo", type="primary")

# Execução da Consulta
if consultar or (pergunta and pergunta.strip()):
    if not pergunta.strip():
        st.warning("Por favor, digite uma dúvida antes de consultar o acervo.")
    else:
        with st.spinner("Consultando base vetorial e validando evidências..."):
            try:
                resultado = consultar_rag(
                    pergunta=pergunta.strip(),
                    top_k=top_k_usuario,
                    limiar=limiar_usuario
                )

                st.divider()

                # Painel de Métricas de Verificação
                m1, m2, m3 = st.columns(3)
                with m1:
                    status_texto = "Bloqueada (Fora do Escopo)" if resultado["recusou"] else "Fundamentada"
                    st.metric("Status da Verificação", status_texto)
                with m2:
                    st.metric("Maior Similaridade", f"{resultado['maior_similaridade'] * 100:.2f}%")
                with m3:
                    st.metric("Trechos Aprovados", len(resultado["trechos"]))

                # Abas de Resposta e Fontes
                aba_resposta, aba_fontes = st.tabs([
                    "📄 Resposta Fundamentada",
                    f"📚 Fontes e Evidências ({len(resultado['trechos'])})"
                ])

                with aba_resposta:
                    if resultado["recusou"]:
                        st.warning(resultado["resposta"])
                    else:
                        st.markdown(
                            f'<div class="answer-card">{resultado["resposta"]}</div>',
                            unsafe_allow_html=True
                        )

                with aba_fontes:
                    if not resultado["trechos"]:
                        st.info("Nenhum trecho atingiu o limiar mínimo de similaridade para esta pergunta.")
                    else:
                        for i, t in enumerate(resultado["trechos"], start=1):
                            with st.expander(
                                f"Trecho {i} • {t['fonte']} (Página {t['pagina']}) — Similaridade: {t['similaridade']*100:.2f}%"
                            ):
                                st.write(t["texto"])

            except Exception as e:
                st.error(f"Erro ao processar a consulta: {e}")