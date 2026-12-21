# 📄 General PDF Question Answering Chatbot

A Streamlit web app that lets you upload any text-based PDF and ask questions about it. It uses **Retrieval-Augmented Generation (RAG)** with **LangChain, FAISS, Hugging Face embeddings** and Google Gemini, and shows the source pages for each answer.

**Live demo:** [https://general-pdf-question-answering-chatbot-dt2sx4jboq4dzcir9udnnw.streamlit.app/](https://general-pdf-question-answering-chatbot-vff5hq3u8xhv8thb4h2wnb.streamlit.app/)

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

## How It Works

The application follows a Retrieval-Augmented Generation (RAG) pipeline.

```text
Upload PDF
    ↓
Extract Text and Metadata
    ↓
Split Document into Chunks
    ↓
Generate Embeddings using MiniLM
    ↓
Store Embeddings in FAISS
    ↓
User Asks a Question
    ↓
Rewrite Follow-up Questions using Chat History
    ↓
Retrieve Relevant Chunks
    ↓
Send Retrieved Context to Gemini
    ↓
Generate Answer with Source Page References
```

For broad questions such as "summarize the document" or "list all stories", the application can use the full document text instead of standard similarity-based retrieval. For very large PDFs, condensed notes are used to manage context size.

## Tested Document

The chatbot was tested using the following PDF:

- **PDF Name:** Short Stories in English for Beginners
- **Total Pages:** 200
- **Total Chunks:** 340
- **Chunk Size:** 1000 characters
- **Chunk Overlap:** 200 characters

Testing included questions about the book title, author, story content and other information available in the document.
## Run locally

```bash
git clone https://github.com/MousinaB/General-PDF-Question-Answering-Chatbot.git
cd General-PDF-Question-Answering-Chatbot
pip install -r requirements.txt
export GOOGLE_API_KEY="your-gemini-api-key"
streamlit run app.py
```



## Deploy on Streamlit Community Cloud

1. Push this repo to GitHub.
2. Create an app with main file `app.py` and Python 3.11.
3. Under **Advanced settings → Secrets**, add:
   ```
   GOOGLE_API_KEY = "your-gemini-api-key"
   ```

Never commit API keys to the repo.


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
