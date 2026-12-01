# Assistente de Dúvidas sobre LGPD (RAG)

Aplicação desenvolvida para a disciplina de **Engenharia de Inteligência Artificial** utilizando arquitetura **RAG (Retrieval-Augmented Generation)** para responder dúvidas com base exclusiva na LGPD e em guias/resoluções oficiais da ANPD.

## Arquitetura do Pipeline
- **Extração e Chunking:** `pypdf` com blocos de 1200 caracteres e sobreposição de 200 caracteres, preservando arquivo e página nos metadados.
- **Embeddings e Base Vetorial:** Modelo local `all-MiniLM-L6-v2` armazenado em `ChromaDB` (similaridade de cosseno).
- **Recuperação e Segurança:** Top-K = 10 e limiar de similaridade (`0.45`) com bloqueio preventivo antes da geração.
- **Geração:** Google Gemini API (`gemini-3.8-flash` / `gemini-3.1-flash-lite`) com descoberta dinâmica de modelos ativos e instrução restritiva de citação obrigatória de fonte e página.
- **Interface:** `Streamlit`.

## Como Executar
1. Ative o ambiente virtual: `.\venv\Scripts\Activate.ps1`
2. Instale as dependências: `pip install -r requirements.txt`
3. Configure a chave da API: `$env:GEMINI_API_KEY="sua_chave"`
4. Indexe os documentos da pasta `docs/`: `python rag_core.py`
5. Inicie a interface web: `streamlit run app.py`
6. Execute a matriz de testes: `python run_tests.py`