# 📄 PDFGPT

A local PDF question-answering tool powered by **Ollama** (Gemma 3 4B) and **Gradio**. Upload a PDF, and the app extracts text, builds embeddings, and lets you ask questions — all running on your machine.

## Features

- **PDF text extraction** — reads pages with PyMuPDF
- **Chunking** — splits text into overlapping word-level chunks
- **Semantic search** — embeds chunks with `nomic-embed-text` and finds top-K matches via cosine similarity
- **LLM-powered answers** — sends relevant context to Gemma 3 4B for grounded, page-cited answers
- **Summarisation** — hierarchical summarisation for long documents
- **Gradio UI** — simple web interface to upload PDFs and chat

## Tech Stack

| Component | Tool |
|-----------|------|
| LLM | [Ollama](https://ollama.com/) — `gemma3:4b` |
| Embeddings | `nomic-embed-text` via Ollama |
| PDF parsing | PyMuPDF |
| Vector math | NumPy (cosine similarity) |
| Web UI | Gradio |

## Project Structure

```
PDFGPT/
├── app.py           # Core logic: PDF reading, chunking, embedding, search, QA
├── ui.py            # Gradio web interface
├── hello.py         # Gradio learning / scratch file
├── requirements.txt # Python dependencies
└── Readme.md
```

## Setup

### Prerequisites

- **Python 3.11+**
- **Ollama** installed and running ([install guide](https://ollama.com/download))

### 1. Clone & create virtual environment

```bash
git clone <your-repo-url>
cd PDFGPT
python -m venv venv
venv\Scripts\activate      # Windows
# source venv/bin/activate  # macOS/Linux
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Pull the Ollama models

```bash
ollama pull gemma3:4b
ollama pull nomic-embed-text
```

### 4. Run the app

```bash
python ui.py
```

Then open **http://localhost:7860** in your browser.

## How It Works

1. **Upload** a PDF via the Gradio UI
2. **`read_pdf()`** extracts text from each page into a list of strings
3. **`make_chunk()`** splits page text into chunks of ~75 words
4. **`embed_chunks()`** generates normalised vector embeddings for each chunk
5. **Ask a question** → `search()` finds the top-5 most similar chunks via cosine similarity
6. **`answer_system()`** builds a prompt with the retrieved context and gets a cited answer from the LLM

## License

MIT
