import json, os, faiss
from pdf_processor import extract_pages
from chunking import chunk_pages
from embeddings import embed, model
INDEX,META="vector_db/index.faiss","vector_db/chunks.json"
def load():
    if not os.path.exists(META): return None,[]
    with open(META,encoding="utf-8") as f: chunks=json.load(f)
    return (faiss.read_index(INDEX) if chunks else None),chunks
def rebuild(progress=lambda x,m:None):
    files=sorted(f for f in os.listdir("documents") if f.lower().endswith(".pdf"))
    chunks=[]
    for i,f in enumerate(files):
        progress(i/len(files),f"Reading {f}")
        try: chunks+=chunk_pages(extract_pages("documents/"+f),model().tokenizer,f)
        except Exception as e: progress(i/len(files),f"Skipped {f}: {e}")
    os.makedirs("vector_db",exist_ok=True)
    if chunks:
        v=embed([c["text"] for c in chunks])
        index=faiss.IndexFlatIP(v.shape[1]); index.add(v); faiss.write_index(index,INDEX)
    with open(META,"w",encoding="utf-8") as f: json.dump(chunks,f)
    return len(chunks)
def search(query,docs=None,k=4):
    index,chunks=load()
    if index is None: return []
    q=embed(["Represent this sentence for searching relevant passages: "+query])
    scores,ids=index.search(q,len(chunks))
    hits=[{**chunks[i],"score":float(s)} for s,i in zip(scores[0],ids[0]) if not docs or chunks[i]["doc"] in docs]
    return hits[:k]
