# RAG-Based Dataset Chatbot

A Retrieval-Augmented Generation chatbot that answers **only** from a supplied dataset
(sample: a college FAQ in `data/college_faq.csv`). If the answer isn't there, it replies:
*"I could not find this information in the provided dataset."*

## Architecture
User question → Sentence-Transformers embedding → FAISS index → top-k records → LLM prompt with context → grounded answer → Streamlit UI

Two layers enforce grounding:
1. **Similarity threshold** - if the best match scores below the threshold, the LLM is never called.
2. **Strict prompt** - the LLM must answer only from context or return the refusal sentence.

## Setup
```bash
python -m venv venv
venv\Scripts\activate          # Windows  (Mac/Linux: source venv/bin/activate)
pip install -r requirements.txt
```

### LLM option A - Groq (free API key at console.groq.com)
```bash
set GROQ_API_KEY=your_key      # Windows  (Mac/Linux: export GROQ_API_KEY=your_key)
```
### LLM option B - Ollama (local)
```bash
ollama pull llama3.2
```
Then choose `ollama` in the app sidebar.

## Run
```bash
streamlit run app.py
```
Generate the test report (needs the LLM configured):
```bash
python evaluate.py groq        # or: python evaluate.py ollama
```
This writes `test_report.md` (12 questions: factual, paraphrased, out-of-dataset).

## Project structure
| File | Purpose |
|---|---|
| `data/college_faq.csv` | Source dataset (28 FAQ records) |
| `rag_core.py` | Load/clean, embeddings, FAISS, retrieval, grounded generation |
| `app.py` | Streamlit chat UI with sources, scores, history, dataset upload, LLM choice |
| `evaluate.py`, `test_questions.csv` | Automated test run → `test_report.md` |

## Using your own dataset
Upload a CSV/JSON in the sidebar. Any columns work (each row becomes one chunk); `question`/`answer` columns are used for cleaning if present.

## Submission checklist
- [x] Dataset, source code, requirements.txt, README
- [ ] Screenshots of the running chatbot (take 3-4: factual, paraphrased, out-of-dataset, sources expanded)
- [ ] `test_report.md` after running `evaluate.py` - add a short note on any ❌ and the threshold you tuned
"# Rag_Based_Chatbot" 
