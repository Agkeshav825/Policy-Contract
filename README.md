# Policy & Contract Q&A
## Setup (Python 3.10 to 3.12)
    python -m venv .venv
    .venv\Scripts\activate          # macOS/Linux: source .venv/bin/activate
    pip install -r requirements.txt
    python get_documents.py
    python -c "import vector_store as v; print(v.rebuild())"
    streamlit run app.py
The first run downloads the embedding model, so it needs internet.

Optional, for written answers: install Ollama (ollama.com), then `ollama pull llama3.2`.
Without it, the app quotes the closest sentence from the document.

## How it works
PDF -> pypdf (per page) -> 480-token chunks, 80 overlap -> bge-small embeddings -> FAISS
-> similarity threshold -> Ollama or exact quote -> answer with page and passage.

## Evaluation
Run `python evaluation.py`, then fill in the manual_review column. Report your reviewed numbers.

## Limits
- These checks reduce hallucination but cannot guarantee none.
- Scanned PDFs need OCR, which is not included.
- Page numbers refer to the PDF. The three sample PDFs are generated from public GitHub text
  (the handbook file is the benefits section only).
- Chat history lasts for the browser session.

## Not implemented (future work)
Document comparison, summaries, FAQs, source history search, recent activity, onboarding, custom shortcuts.
