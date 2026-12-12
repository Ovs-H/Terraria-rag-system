"""Run from the repository root: streamlit run app.py."""
import os
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent / "source"))
import streamlit as st

st.set_page_config(page_title="Terraria Knowledge Assistant", page_icon="🌳", layout="wide")
st.title("🌳 Terraria Knowledge Assistant")
st.caption("Answers grounded in Terraria Wiki • E5 embeddings • Qdrant retrieval")

@st.cache_resource
def resources():
    from sentence_transformers import SentenceTransformer
    from qdrant_store import get_client
    return get_client(), SentenceTransformer(os.getenv("EMBEDDING_MODEL", "intfloat/multilingual-e5-small"), device="cpu")

with st.sidebar:
    st.header("Search settings")
    top_k = st.slider("Retrieved passages", 1, 10, 5)
    generate = st.toggle("Generate an answer", value=bool(os.getenv("OPENROUTER_API_KEY")))
    st.write("Sources: 20 Terraria Wiki pages in dataset_raw/.")
    st.caption("The model may be wrong. Check the source passages below.")

with st.form("question"):
    question = st.text_input("Ask about Terraria", placeholder="How do I summon Duke Fishron?", max_chars=2000)
    submitted = st.form_submit_button("Ask", type="primary")

if submitted and question.strip():
    try:
        with st.spinner("Searching the knowledge base…"):
            from search import search
            client, model = resources()
            results = search(question.strip(), client, model, top_k)
        if not results:
            st.warning("No passages found. Index dataset_raw first.")
        elif generate:
            with st.spinner("Preparing a grounded answer…"):
                from generation import generate_answer
                answer = generate_answer(question.strip(), results)
            st.subheader("Answer")
            st.write(answer)
        else:
            st.info("Retrieval mode. Enable generation after configuring the server API key.")
        st.subheader("Retrieved sources")
        for i, result in enumerate(results, 1):
            with st.expander(f"[{i}] {result['source']} · similarity {result['score']:.3f}", expanded=i == 1):
                st.text(result['text'])
                st.caption(f"Chunk {result['chunk_id']}; cosine similarity is not a probability.")
    except Exception:
        st.error("The request failed. Check the server logs, Qdrant index, model download and API configuration.")
        import logging
        logging.exception("Terraria request failed")
