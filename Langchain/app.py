import os
import tempfile

import streamlit as st
from pypdf import PdfReader
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate

MODEL_NAME = os.environ.get("GEMINI_MODEL", "gemini-3.7-flash")

PROMPT = ChatPromptTemplate.from_template("""
You are a helpful PDF Question Answering Assistant.
Answer the question using only the document context below.

Instructions:
1. Understand what the user is really asking, then answer clearly and simply.
2. You may combine information from different parts of the context
   and draw straightforward conclusions from it.
3. For summaries, give the main ideas in bullet points.
4. Explain technical terms in simple language when asked.
5. If the context answers only part of the question, give that part and
   say which part is missing from the document.
6. If the context has nothing relevant, say:
   "This information is not available in the uploaded document."
7. Never add facts that are not in the context.
8. For counts or calculations, show the numbers you used. If the context
   may be incomplete, say that the count may not cover the whole document.
9. Mention page numbers like (Page 4) when the context shows them.

Document Context:
{context}

User Question:
{question}

Answer:
""")


@st.cache_resource(show_spinner="Loading embedding model...")
def get_embeddings():
    return HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")


@st.cache_resource
def get_llm():
    return ChatGoogleGenerativeAI(model=MODEL_NAME)


def build_index(uploaded_file):
    """Save upload to a temp file, extract text + metadata, build FAISS index."""
    with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
        tmp.write(uploaded_file.getvalue())
        path = tmp.name

    meta = PdfReader(path).metadata
    title = getattr(meta, "title", None) if meta else None
    author = getattr(meta, "author", None) if meta else None

    docs = PyPDFLoader(path).load()
    chunks = RecursiveCharacterTextSplitter(
        chunk_size=1000, chunk_overlap=200
    ).split_documents(docs)
    db = FAISS.from_documents(chunks, get_embeddings())
    os.remove(path)

    full_text = "\n\n".join(
        f"[Page {d.metadata.get('page', 0) + 1}]\n{d.page_content}" for d in docs
    )
    return db, {"file": uploaded_file.name, "title": title, "author": author,
                "pages": len(docs), "chunks": len(chunks), "full_text": full_text,
                "empty": len(full_text.strip()) < 50}


BROAD_WORDS = ["summar", "overview", "main point", "key point", "about this",
               "what is this", "main idea", "all the", "list all", "how many",
               "count", "every ", "entire", "whole document", "conclusion",
               "findings", "key takeaway", "outline"]
FULL_TEXT_LIMIT = 200_000   # characters sent directly to Gemini
BATCH_SIZE = 25_000
MAX_BATCHES = 12


def to_text(response):
    if isinstance(response.content, list):
        return "\n".join(
            i["text"] for i in response.content
            if isinstance(i, dict) and i.get("type") == "text"
        )
    return response.content


def standalone_question(question, history):
    """Rewrite follow-up questions so retrieval works without chat memory."""
    if not history:
        return question
    convo = "\n".join(f"{m['role']}: {m['content'][:500]}" for m in history[-6:])
    msg = (
        "Rewrite the last user question as a standalone question, using the "
        "conversation for context. Return only the rewritten question.\n\n"
        f"Conversation:\n{convo}\n\nLast question: {question}\n\nStandalone question:"
    )
    try:
        return to_text(get_llm().invoke(msg)).strip() or question
    except Exception:
        return question


def broad_answer(question, info):
    """Answer whole-document questions from the full text (or batch summaries)."""
    text = info["full_text"]
    if len(text) <= FULL_TEXT_LIMIT:
        context = text
        note = "Full document used."
    else:
        step = max(BATCH_SIZE, len(text) // MAX_BATCHES)
        parts = [text[i:i + step] for i in range(0, len(text), step)]
        notes = []
        for p in parts:
            r = get_llm().invoke(
                f"Extract the facts relevant to this question: '{question}'. "
                f"Keep page markers like [Page N].\n\n{p}"
            )
            notes.append(to_text(r))
        context = "\n\n".join(notes)
        note = "Large document: answered from condensed notes of every section."
    response = get_llm().invoke(PROMPT.format_messages(context=context, question=question))
    return to_text(response), [], note


def ask_pdf(question, db, info, history):
    q = question.lower().strip()

    if any(w in q for w in ["title", "name of book", "book name", "pdf name", "document name"]):
        return info["title"] or info["file"], [], None, ""
    if "author" in q or "who wrote" in q:
        return info["author"] or "Author information is not available in PDF metadata.", [], None, ""

    question = standalone_question(question, history)

    if any(w in question.lower() for w in BROAD_WORDS):
        answer, pages, note = broad_answer(question, info)
        return answer, pages, None, note

    results = db.as_retriever(
        search_type="mmr", search_kwargs={"k": 8, "fetch_k": 30}
    ).invoke(question)
    context = "\n\n".join(
        f"[Page {d.metadata.get('page', 0) + 1}]\n{d.page_content}" for d in results
    )
    response = get_llm().invoke(PROMPT.format_messages(context=context, question=question))

    pages = sorted({str(d.metadata.get("page", 0) + 1) for d in results}, key=int)
    return to_text(response), pages, results, ""


st.set_page_config(page_title="General PDF Chatbot", page_icon="📄")
st.title("📄 General PDF Question Answering Chatbot")
st.caption("LangChain · FAISS · Hugging Face embeddings · Gemini")

if not os.environ.get("GOOGLE_API_KEY"):
    st.error("GOOGLE_API_KEY is not set. Add it as a secret / environment variable.")
    st.stop()

uploaded = st.file_uploader("Upload a PDF", type="pdf")

if uploaded:
    if st.session_state.get("file_name") != uploaded.name:
        with st.spinner("Reading and indexing your PDF..."):
            st.session_state.db, st.session_state.info = build_index(uploaded)
        st.session_state.file_name = uploaded.name
        st.session_state.messages = []

    info = st.session_state.info
    st.success(f"{info['file']} — {info['pages']} pages, {info['chunks']} chunks")
    if info["empty"]:
        st.warning("No text could be extracted. This looks like a scanned PDF and needs OCR.")

    for m in st.session_state.messages:
        with st.chat_message(m["role"]):
            st.markdown(m["content"])

    if question := st.chat_input("Ask a question about your PDF"):
        st.session_state.messages.append({"role": "user", "content": question})
        with st.chat_message("user"):
            st.markdown(question)

        with st.chat_message("assistant"):
            results = None
            try:
                with st.spinner("Thinking..."):
                    answer, pages, results, note = ask_pdf(
                        question, st.session_state.db, info,
                        st.session_state.messages[:-1],
                    )
                text = answer + (f"\n\n**Source pages:** {', '.join(pages)}" if pages else "")
                if note:
                    text += f"\n\n*{note}*"
            except Exception as e:
                text = f"Error: {e}"
            st.markdown(text)
            if results:
                with st.expander("Retrieved text (for debugging)"):
                    for d in results:
                        st.caption(f"Page {d.metadata.get('page', 0) + 1}")
                        st.write(d.page_content)
        st.session_state.messages.append({"role": "assistant", "content": text})
else:
    st.info("Upload a PDF to start asking questions.")
