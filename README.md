# General PDF Question Answering Chatbot using LangChain and RAG

## Project Overview

The **General PDF Question Answering Chatbot** is an AI-powered application that allows users to upload PDF documents and ask questions about their content.

The system uses **Retrieval-Augmented Generation (RAG)** to retrieve relevant information from uploaded documents and generate context-based answers using Google's Gemini model.

It is designed to work with different types of PDF documents, including:
- Research papers
- Textbooks and study materials
- Technical documentation
- Project reports
- Business documents
- Books and other PDF files

## Objectives

- Build a general-purpose PDF question-answering system.
- Extract text and metadata from PDF documents.
- Convert document text into numerical embeddings.
- Store embeddings in a FAISS vector database.
- Retrieve relevant information based on user questions.
- Generate answers using Gemini.
- Display source page numbers to help users locate information.

## Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python |
| Development Environment | Google Colab |
| PDF Processing | PyPDFLoader, PyPDF |
| Text Splitting | RecursiveCharacterTextSplitter |
| Embedding Model | Hugging Face - all-MiniLM-L6-v2 |
| Vector Database | FAISS |
| LLM | Google Gemini |
| Framework | LangChain |
| Retrieval Architecture | Retrieval-Augmented Generation (RAG) |

## System Architecture

```text
              Upload PDF
                  |
                  v
             PDF Loader
                  |
                  v
          Text Extraction
                  |
                  v
            Text Splitting
                  |
                  v
          Hugging Face Embeddings
                  |
                  v
             FAISS Database
                  |
                  v
             User Question
                  |
                  v
          Semantic Retrieval
                  |
                  v
          Relevant Text Chunks
                  |
                  v
           Gemini LLM + Prompt
                  |
                  v
          Generated Answer
                  |
                  v
        Answer + Source Page Numbers
```

## Project Workflow

### 1. PDF Upload

Users upload a PDF document through Google Colab.

The uploaded file is processed dynamically rather than using a predefined document.

### 2. PDF Text Extraction

`PyPDFLoader` extracts text and page metadata from the uploaded PDF.

PDF metadata is also extracted using `PyPDF`, including:
- PDF filename
- Document title
- Author

### 3. Text Splitting

The extracted document is divided into smaller chunks using `RecursiveCharacterTextSplitter`.

Current configuration:

- Chunk Size: 500 characters
- Chunk Overlap: 50 characters

Chunking helps process large documents and retrieve relevant information efficiently.

### 4. Embeddings Generation

The Hugging Face model `sentence-transformers/all-MiniLM-L6-v2` converts document chunks into numerical vector representations.

These embeddings capture semantic information and support similarity-based retrieval.

### 5. Vector Database

FAISS is used to store document embeddings and perform similarity searches.

It helps retrieve relevant document chunks based on the user's question.

### 6. Retrieval-Augmented Generation (RAG)

The system follows a RAG architecture.

When a user asks a question:

1. The question is passed to the retriever.
2. FAISS retrieves the five most relevant document chunks.
3. The retrieved content is added to the prompt.
4. Gemini generates an answer using the provided context.
5. The chatbot displays the answer and source page numbers.

### 7. Interactive Chatbot

The chatbot accepts multiple questions through an interactive input loop.

Users can continue asking questions until they type `exit`.

## Example Questions

The chatbot supports different types of document-related questions.

| Question Type | Example |
|---|---|
| Document Information | What is this document about? |
| Author Information | Who is the author? |
| Summarization | Summarize this document. |
| Concept Explanation | Explain the main concepts. |
| Research Analysis | What methodology is used? |
| Findings | What are the important findings? |
| Information Retrieval | Explain the key points discussed. |

## Current Features

- Dynamic PDF uploading.
- PDF text extraction.
- PDF metadata extraction.
- Text chunking.
- Hugging Face embeddings.
- FAISS vector storage.
- Semantic document retrieval.
- Gemini-based answer generation.
- Context-based question answering.
- Source page number display.
- Interactive chatbot.

## Limitations

- The current implementation processes one PDF at a time.
- Scanned PDFs may require OCR.
- Complex tables, equations, and figures may require additional extraction techniques.
- Retrieval is limited to the five most relevant chunks by default.
- Questions requiring information across the entire document, such as counting all characters or occurrences, may require additional processing.
- Answer quality depends on document extraction, retrieval relevance, and the available context.
- Gemini API usage is subject to applicable quotas and rate limits.

## Future Improvements

- Develop a user-friendly web interface.
- Deploy the application on Hugging Face Spaces.
- Support multiple PDF uploads.
- Add conversation history and memory.
- Improve retrieval using hybrid search and reranking.
- Add OCR support for scanned documents.
- Improve extraction of tables, mathematical equations, and figures.
- Add document-wide summarization and information extraction.
- Provide downloadable answers and summaries.

## How to Run

The current implementation is developed in Google Colab.

1. Open the Google Colab notebook.
2. Install the required libraries.
3. Upload a PDF document.
4. Extract PDF text and metadata.
5. Split the document into chunks.
6. Generate embeddings.
7. Create the FAISS vector database.
8. Configure the Gemini API key.
9. Run the RAG pipeline.
10. Start asking questions about the uploaded document.

## Project Status

**Current Stage:** Core RAG pipeline implemented and tested in Google Colab.

**Planned:** Web UI development and Hugging Face Spaces deployment.

