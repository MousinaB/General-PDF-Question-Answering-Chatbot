# 📄 General PDF Question Answering Chatbot

A Streamlit web app that lets you upload any text-based PDF and ask questions about it. It uses **Retrieval-Augmented Generation (RAG)** with LangChain, FAISS, Hugging Face embeddings and Google Gemini, and shows the source pages for each answer.

**Live demo:** https://general-pdf-question-answering-chatbot-dt2sx4jboq4dzcir9udnnw.streamlit.app/

## Features

- Upload any text-based PDF and chat with it
- PDF title and author read from the file's metadata
- Semantic retrieval with FAISS and `all-MiniLM-L6-v2` embeddings (MMR search for varied results)
- Whole-document questions (summaries, lists, overviews) answered from the full text
- Follow-up questions understood through chat history
- Source page numbers shown with answers, plus a debug view of the retrieved text
- Warning for scanned PDFs that have no extractable text
- Optional: visitors can use their own Gemini API key from the sidebar

## Tech stack

| Component | Technology |
| --- | --- |
| Language | Python |
| Web app | Streamlit |
| PDF processing | PyPDFLoader, pypdf |
| Text splitting | RecursiveCharacterTextSplitter (1000 characters, 200 overlap) |
| Embeddings | Hugging Face `sentence-transformers/all-MiniLM-L6-v2` |
| Vector database | FAISS |
| LLM | Google Gemini (default `gemini-3.7-flash`) |
| Framework | LangChain |

## How it works

```
Upload PDF → extract text + metadata → split into chunks → embed with MiniLM
→ store in FAISS → user question → (rewrite follow-ups) → retrieve chunks
→ Gemini answers using only the retrieved context → answer + source pages
```

Broad questions such as "summarize" or "list all" skip retrieval and use the full document text (or condensed notes for very large PDFs).

## Run locally

```bash
git clone https://github.com/MousinaB/General-PDF-Question-Answering-Chatbot.git
cd General-PDF-Question-Answering-Chatbot
pip install -r requirements.txt
export GOOGLE_API_KEY="your-gemini-api-key"
streamlit run app.py
```

Get a free key from [Google AI Studio](https://aistudio.google.com/app/apikey). Optionally set `GEMINI_MODEL` to use a different Gemini model.

## Deploy on Streamlit Community Cloud

1. Push this repo to GitHub.
2. On [share.streamlit.io](https://share.streamlit.io), create an app with main file `app.py` and Python 3.11.
3. Under **Advanced settings → Secrets**, add:
   ```
   GOOGLE_API_KEY = "your-gemini-api-key"
   ```

Never commit API keys to the repo.

## Docker (optional)

```bash
docker build -t pdf-chatbot .
docker run -p 7860:7860 -e GOOGLE_API_KEY="your-key" pdf-chatbot
```

## Notebook

`General_PDF_Chatbot.ipynb` is the original Google Colab prototype of the pipeline.

## Limitations

- One PDF at a time
- Scanned PDFs need OCR, which is not included yet
- Tables, equations and figures are not extracted well
- Exact counts across a very large document can be unreliable
- Gemini API quotas and rate limits apply

## Future improvements

- OCR for scanned documents
- Multiple PDF uploads
- Hybrid search and reranking
- Better table and figure extraction
- Downloadable answers and summaries
