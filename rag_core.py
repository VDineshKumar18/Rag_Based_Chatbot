"""Core RAG logic: load data -> embed -> FAISS index -> retrieve -> grounded generation."""
import os
import json
import numpy as np
import pandas as pd
import faiss
import requests
from sentence_transformers import SentenceTransformer

REFUSAL = "I could not find this information in the provided dataset."
EMBED_MODEL = "all-MiniLM-L6-v2"
DEFAULT_GROQ_MODEL = "openai/gpt-oss-20b"
DEFAULT_OLLAMA_MODEL = "llama3.2"

SYSTEM_PROMPT = f"""You are a warm, friendly assistant that helps people with questions about a dataset.
Answer using only the retrieved context. If the context does not contain the answer, say: "{REFUSAL}" Do not invent facts.

How to respond:
- Talk like a helpful, friendly person (similar to ChatGPT or Claude): natural, warm and conversational, never a bare one-word or one-line reply.
- Start with the direct answer, then add the useful details from the context in 2-4 sentences. Use a short bullet list when there are several items or steps.
- End with a brief, friendly follow-up offer when it fits (for example, offering related info that IS in the context).
- Every fact, number, date, name and link must come from the context. Never add outside knowledge.
- If the context does not answer the question, reply kindly, include this exact sentence: "{REFUSAL}", and, if the context has related information, mention it as something you can help with instead.
- Earlier chat messages are only for understanding follow-up questions. Never take facts from them, only from the context.
- Do not mention words like "Record 1" or "context"; say "the dataset" if you need to refer to your source."""


# ---------- 1. Load & clean ----------
def load_dataset(path_or_file) -> pd.DataFrame:
    """Read CSV/JSON, normalise column names, drop empty and duplicate records."""
    name = getattr(path_or_file, "name", str(path_or_file)).lower()
    df = pd.read_json(path_or_file) if name.endswith(".json") else pd.read_csv(path_or_file)
    df.columns = [str(c).strip().lower() for c in df.columns]
    df = df.dropna(how="all")
    df = df.map(lambda x: x.strip() if isinstance(x, str) else x)
    key_cols = [c for c in ("question", "answer") if c in df.columns]
    if key_cols:
        df = df.dropna(subset=key_cols)
    df = df.drop_duplicates().reset_index(drop=True)
    return df


# ---------- 2. Prepare documents ----------
def build_documents(df: pd.DataFrame) -> list[str]:
    """Turn every row into one searchable text chunk (works for any columns)."""
    docs = []
    for _, row in df.iterrows():
        parts = [f"{col.capitalize()}: {val}" for col, val in row.items()
                 if col != "id" and pd.notna(val) and str(val).strip()]
        docs.append("\n".join(parts))
    return docs


# ---------- 3 & 4. Embeddings + vector index ----------
class RAGIndex:
    def __init__(self, df: pd.DataFrame, model_name: str = EMBED_MODEL):
        self.df = df
        self.docs = build_documents(df)
        self.model = SentenceTransformer(model_name)
        emb = self.model.encode(self.docs, convert_to_numpy=True,
                                normalize_embeddings=True).astype("float32")
        self.index = faiss.IndexFlatIP(emb.shape[1])  # inner product == cosine (normalised)
        self.index.add(emb)

    # ---------- 5. Retrieve ----------
    def search(self, query: str, k: int = 3) -> list[dict]:
        q = self.model.encode([query], convert_to_numpy=True,
                              normalize_embeddings=True).astype("float32")
        scores, ids = self.index.search(q, min(k, len(self.docs)))
        return [{"row": int(i), "score": float(s), "text": self.docs[i]}
                for s, i in zip(scores[0], ids[0]) if i != -1]


# ---------- 6 & 7. Grounded generation ----------
def build_prompt(question: str, contexts: list[dict]) -> str:
    ctx = "\n\n".join(f"[Record {i+1}]\n{c['text']}" for i, c in enumerate(contexts))
    return f"Context:\n{ctx}\n\nQuestion: {question}\n\nAnswer (only from the context):"


def call_llm(prompt: str, provider: str, model: str | None = None, history: list | None = None) -> str:
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    for m in (history or [])[-6:]:
        messages.append({"role": m["role"], "content": m["content"]})
    messages.append({"role": "user", "content": prompt})
    if provider == "groq":
        from groq import Groq
        client = Groq(api_key=os.environ["GROQ_API_KEY"])
        resp = client.chat.completions.create(
            model=model or DEFAULT_GROQ_MODEL, messages=messages, temperature=0.3)
        return resp.choices[0].message.content.strip()
    if provider == "ollama":
        host = os.environ.get("OLLAMA_HOST", "http://localhost:11434")
        r = requests.post(f"{host}/api/chat", timeout=120, json={
            "model": model or DEFAULT_OLLAMA_MODEL, "messages": messages,
            "stream": False, "options": {"temperature": 0.3}})
        r.raise_for_status()
        return r.json()["message"]["content"].strip()
    raise ValueError(f"Unknown provider: {provider}")


SMALL_TALK = [
    (r"^\s*(hi|hello|hey|hii+|good (morning|afternoon|evening))\b",
     "Hi there! 👋 I'm your dataset assistant. Ask me anything about the data I've been given{topics}, and I'll do my best to help."),
    (r"\b(thanks|thank you|thx)\b",
     "You're very welcome! 😊 If you have any other questions about the dataset, just ask."),
    (r"\b(who are you|what can you do|help)\b",
     "I'm a chatbot that answers questions using only the dataset I've been given{topics}. I don't use outside knowledge, so if something isn't in the data I'll tell you honestly. What would you like to know?"),
    (r"^\s*(bye|goodbye|see you)\b",
     "Goodbye! 👋 Come back anytime you have more questions."),
]


def _topics(rag) -> str:
    if "category" in rag.df.columns:
        cats = [str(c) for c in rag.df["category"].dropna().unique()][:8]
        if cats:
            return " (for example: " + ", ".join(cats) + ")"
    return ""


def answer_question(question: str, rag: RAGIndex, k: int = 3, threshold: float = 0.35,
                    provider: str = "groq", model: str | None = None,
                    history: list | None = None) -> dict:
    """Retrieve -> (gate on similarity) -> friendly grounded LLM answer. Returns answer + sources."""
    import re
    for pattern, reply in SMALL_TALK:
        if re.search(pattern, question, re.I):
            return {"answer": reply.format(topics=_topics(rag)), "sources": [], "llm_called": False}

    # Short follow-ups ("and the hostel fee?") borrow the previous user question for retrieval.
    search_q = question
    if history and len(question.split()) < 6:
        prev = [m["content"] for m in history if m["role"] == "user"]
        if prev:
            search_q = prev[-1] + " " + question

    contexts = rag.search(search_q, k)
    # Safety net: if even the best match is weak, refuse without calling the LLM.
    if not contexts or contexts[0]["score"] < threshold:
        msg = (f"{REFUSAL} 😊 I can only answer from the data I've been given"
               f"{_topics(rag)}. Feel free to ask me about any of those, or try rephrasing your question!")
        return {"answer": msg, "sources": contexts, "llm_called": False}
    reply = call_llm(build_prompt(question, contexts), provider, model, history)
    return {"answer": reply, "sources": contexts, "llm_called": True}