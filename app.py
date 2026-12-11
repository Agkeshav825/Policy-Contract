import os, html, streamlit as st
from pypdf import PdfReader
import vector_store as vs
from rag_pipeline import answer
st.set_page_config(page_title="Policy & Contract Q&A",page_icon="📑",layout="wide")
st.markdown("""<style>
@import url('https://fonts.googleapis.com/css2?family=Instrument+Sans:wght@400;500;700&family=Newsreader:wght@400;500&display=swap');
html,body,.stApp,button,input{font-family:'Instrument Sans',sans-serif}
.stApp{background:radial-gradient(900px 400px at 70% -10%,#25315c,#0E1424)}
h1{letter-spacing:-.03em}
[data-testid="stMetric"],[data-testid="stChatMessage"],[data-testid="stExpander"]{background:#ffffff09;border:1px solid #ffffff17;border-radius:12px;padding:.7rem}
blockquote.q{font-family:Newsreader,serif;font-size:1.1rem;line-height:1.7;background:#F5F1E6;color:#1d2233;padding:1rem 1.3rem;border-radius:4px;border-left:5px solid #E5B84B;white-space:pre-wrap}
.stButton button{transition:.2s}.stButton button:hover{transform:translateY(-1px)}
</style>""",unsafe_allow_html=True)
os.makedirs("documents",exist_ok=True)
S=st.session_state; S.setdefault("chat",[])
def files(): return sorted(f for f in os.listdir("documents") if f.lower().endswith(".pdf"))
def reindex():
    bar=st.progress(0.0,"Indexing")
    n=vs.rebuild(lambda x,m:bar.progress(x,m)); bar.empty(); st.toast(f"Indexed {n} passages")
with st.sidebar:
    st.header("📑 Policy & Contract Q&A")
    up=st.file_uploader("Add or replace PDFs",type="pdf",accept_multiple_files=True)
    if st.button("Index documents",type="primary",width="stretch"):
        for u in up or []:
            with open(os.path.join("documents",os.path.basename(u.name)),"wb") as f: f.write(u.getbuffer())
        reindex()
    for f in files():
        a,b=st.columns([5,1]); p="documents/"+f
        try: pages=len(PdfReader(p).pages)
        except Exception: pages="?"
        a.caption(f"{f}  \n{os.path.getsize(p)/1024:.0f} KB, {pages} pages")
        if b.button("✕",key=f,help="Delete"): os.remove(p); reindex(); st.rerun()
    with st.expander("Settings"):
        thr=st.slider("Similarity threshold",0.3,0.8,0.55,0.01)
        llm=st.text_input("Ollama model","llama3.2")
st.title("Your documents. Your answers. Zero guesswork.")
if files() and not os.path.exists(vs.META): reindex()
_,chunks=vs.load(); indexed=sorted({c["doc"] for c in chunks})
for col,label,val in zip(st.columns(3),["Documents indexed","Passages","Questions this session"],[len(indexed),len(chunks),len(S.chat)]):
    col.metric(label,val)
docs=st.multiselect("Search in",indexed,placeholder="All documents")
if not indexed: st.info("Add a PDF in the sidebar, then select Index documents.")
def show(m):
    st.chat_message("user").write(m["q"])
    with st.chat_message("assistant"):
        st.write(m["answer"])
        if m["sources"]:
            top=max(s["score"] for s in m["sources"])
            st.caption(f"Retrieval match {top:.2f}. "+("Quoted directly from the document." if m["mode"]=="extractive" else "Check the source below."))
        for s in m["sources"]:
            with st.expander(f"{s['doc']}, page {s['page']}"):
                st.markdown(f"<blockquote class='q'>{html.escape(s['text'])}</blockquote>",unsafe_allow_html=True)
for m in S.chat: show(m)
pick=None
if indexed and not S.chat:
    for c,q in zip(st.columns(3),["How many vacation days are offered?","Does the license grant trademark rights?","How can I contact the company about privacy?"]):
        if c.button(q): pick=q
with st.form("ask",clear_on_submit=True):
    typed=st.text_input("Question",placeholder="Ask about your documents")
    asked=st.form_submit_button("Ask",type="primary",disabled=not indexed)
q=(typed.strip() if asked else None) or pick
if q:
    try:
        with st.spinner("Searching your documents"): r=answer(q,docs,thr,llm)
        S.chat.append({"q":q,**r}); st.rerun()
    except Exception as e: st.error(f"Could not answer: {e}")
if S.chat:
    out="\n\n".join(f"## {m['q']}\n{m['answer']}\n"+"".join(f"\n- {s['doc']}, page {s['page']}\n\n> "+s['text'].replace('\n','\n> ')+"\n" for s in m['sources']) for m in S.chat)
    a,b=st.columns(2)
    a.download_button("Export with citations",out,"answers.md")
    if b.button("Clear chat"): S.chat=[]; st.rerun()
