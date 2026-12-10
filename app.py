"""Streamlit chat UI.  Run:  streamlit run app.py"""
import streamlit as st
from rag_core import (load_dataset, RAGIndex, answer_question,
                      DEFAULT_GROQ_MODEL, DEFAULT_OLLAMA_MODEL)

st.set_page_config(page_title="Dataset RAG Chatbot", page_icon="🎓")
st.title("🎓 Dataset RAG Chatbot")
st.caption("Answers come only from the loaded dataset.")


@st.cache_resource(show_spinner="Building vector index...")
def get_index(data_source, cache_key: str):
    return RAGIndex(load_dataset(data_source))


with st.sidebar:
    st.header("Settings")
    upload = st.file_uploader("Upload your own dataset (CSV/JSON)", type=["csv", "json"])
    provider = st.selectbox("LLM provider", ["groq", "ollama"])
    model = st.text_input("Model", DEFAULT_GROQ_MODEL if provider == "groq" else DEFAULT_OLLAMA_MODEL)
    k = st.slider("Top-k records", 1, 8, 3)
    threshold = st.slider("Min similarity to answer", 0.0, 0.8, 0.35, 0.01)
    show_sources = st.checkbox("Show sources & scores", True)
    if st.button("Clear chat"):
        st.session_state.messages = []

source = upload if upload else "data/college_faq.csv"
rag = get_index(source, upload.name if upload else "default")

if "messages" not in st.session_state:
    st.session_state.messages = []


def render_sources(sources):
    with st.expander("Sources"):
        for s in sources:
            st.markdown(f"**Row {s['row']}** · similarity `{s['score']:.3f}`")
            st.text(s["text"])


for m in st.session_state.messages:
    with st.chat_message(m["role"]):
        st.write(m["content"])
        if m.get("sources") and show_sources:
            render_sources(m["sources"])

if q := st.chat_input("Ask a question about the dataset..."):
    st.session_state.messages.append({"role": "user", "content": q})
    with st.chat_message("user"):
        st.write(q)
    with st.chat_message("assistant"):
        try:
            with st.spinner("Thinking..."):
                history = [{"role": m["role"], "content": m["content"]}
                           for m in st.session_state.messages[:-1]]
                res = answer_question(q, rag, k, threshold, provider, model, history)
            st.write(res["answer"])
            if show_sources:
                render_sources(res["sources"])
            st.session_state.messages.append(
                {"role": "assistant", "content": res["answer"], "sources": res["sources"]})
        except Exception as e:
            st.error(f"Error: {e}")