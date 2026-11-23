# PDFGPT: remaining steps, from 6b to done

Where you are: Steps 0 to 5 are done and pushed (read, chunk, summarise, embed, search, answer with sources). 6a (Gradio hello page) is done. You are on **6b**.

Rules for every step: write it yourself, run the checks, then commit and push. One commit per step.
```
git add .
git commit -m "message"
git push
```
If you get stuck, paste the code and the exact error into a chat and ask for a hint first.

## Test data for every check
Use `big_report.pdf` and `big_report_answer_key.md`.

| Question | Expected |
|---|---|
| How many trees are planted? | 3,500, page 12 |
| How long did the Mill Road bridge take to rebuild? | 7 months, page 8 |
| What is the total budget? | 940 million rupees, finance chapter (pages 22-23) |
| Who won the cricket match? | "Not found in the document" |

---

# STEP 6: Web UI (file: ui.py)

## 6b: Upload and process the PDF
Build: a `gr.File(file_types=[".pdf"])`, a "Process PDF" button, a status textbox, and a `gr.State(None)` that holds the chunks and vectors.

`load_pdf(file_path)` should:
1. If `file_path` is None, return a friendly message and None for the state.
2. Run `read_pdf`, `make_chunk`, `embed_chunks`.
3. If there are no chunks, return "No text found. This may be a scanned PDF." and None.
4. Otherwise return "Loaded N pages, M chunks" and `{"chunks": chunks, "vectors": vectors}`.

Wire it: `btn.click(load_pdf, inputs=file, outputs=[status, state])`. The values you return must be in the same order as `outputs`.

Checks:
- [ ] big_report.pdf shows the page and chunk counts.
- [ ] Clicking with no file shows the friendly message, no crash.
- [ ] ocr.pdf shows the scanned-PDF message.
- [ ] Commit: "Add PDF upload and processing to UI"

## 6c: Ask questions
Add a question textbox, an "Ask" button, an answer textbox and a sources textbox.

```python
def ask(question, state):
    # 1. state is None -> return "Upload and process a PDF first.", ""
    # 2. question is blank -> return "Please type a question.", ""
    # 3. result = answer_system(question, state["chunks"], state["vectors"])
    # 4. build a sources string such as "Pages: 12, 13"
    # 5. return the answer, then the sources string
```
Wire it: `ask_btn.click(ask, inputs=[question_box, state], outputs=[answer_box, sources_box])`.

Checks:
- [ ] Ask before processing a PDF: you get the "upload first" message.
- [ ] Empty question: you get the "type a question" message.
- [ ] All four test questions match the table above.
- [ ] Commit: "Add question answering to UI"

## 6d: Summarise button
Add a "Summarise" button and a summary textbox. The function takes `state`, checks for None, and returns `summarise_pdf(state["chunks"], grp_size=10)`.
- It takes minutes on big_report.pdf with a local model. Test first with `testpdf.pdf`.
- Gradio shows a spinner while it runs.

Checks:
- [ ] testpdf.pdf gives a short summary.
- [ ] big_report.pdf finishes. Check the summary against the answer key: does it mention chapters from the end? (A small model may not. Note the result for your README.)
- [ ] Commit: "Add summarise button to UI"

## 6e: Layout polish (optional, 30 minutes)
Use `gr.Markdown` for a title and a short description, `gr.Row` and `gr.Column` to put upload on the left and chat on the right, and `examples=` or a few example questions. Take a screenshot for the README.

Run it with `python ui.py` and open the address it prints.

---

# STEP 7: REST API (file: server.py)

Install: `pip install fastapi uvicorn python-multipart`

Name the variable `api`, not `app`, because you already have `app.py`:
```python
from fastapi import FastAPI, UploadFile, HTTPException
from pydantic import BaseModel
import uuid, tempfile, shutil
from app import read_pdf, make_chunk, embed_chunks, answer_system, summarise_pdf

api = FastAPI()
DOCS = {}          # doc_id -> {"name":..., "chunks":..., "vectors":...}

class Question(BaseModel):
    doc_id: str
    question: str
```

Endpoints (use plain `def`, not `async def`, because embedding and the LLM block):
1. `POST /documents`: upload a file. If the name doesn't end in `.pdf`, raise `HTTPException(400, ...)`. Save it to a temp file, process it, raise 422 if there is no text, store it in `DOCS` under `uuid.uuid4().hex`, return `{"doc_id", "pages", "chunks"}`.
2. `GET /documents`: list the ids and names.
3. `POST /ask`: takes a `Question`. Unknown `doc_id` gives `HTTPException(404, ...)`. Empty question gives 400. Return the dict from `answer_system`. Wrap the LLM call in `try/except` and return 503 with "Is Ollama running?" if it fails.
4. `POST /documents/{doc_id}/summary`: returns `{"summary": ...}`.

Run: `uvicorn server:api --reload`, then open `http://127.0.0.1:8000/docs`. That page lets you test every endpoint by clicking.

Checks:
- [ ] Upload big_report.pdf in /docs and copy the doc_id.
- [ ] /ask with the trees question returns 3,500 and sources.
- [ ] Wrong doc_id gives 404, a .txt upload gives 400.
- [ ] Stop Ollama and call /ask: you get 503, not a crash. (Restart it afterwards.)
- [ ] Commit: "Add FastAPI endpoints"

---

# STEP 8: Tests, caching, docs, cleanup

## 8a: Pytest (file: tests/test_app.py)
Install: `pip install pytest`. The tests must not need Ollama. Use `monkeypatch` to replace the model calls.

```python
import numpy as np
import app

def test_blank_page_skipped():
    chunks = app.make_chunk(["one two three", "", "four five"], chunk_size=2)
    assert [c["page_no"] for c in chunks] == [1, 1, 3]

def test_search_returns_best_chunk(monkeypatch):
    chunks = [{"page_no": 1, "text": "a"}, {"page_no": 2, "text": "b"}]
    vectors = np.array([[1.0, 0.0], [0.0, 1.0]])
    monkeypatch.setattr(app, "embed_text", lambda texts: [[0.0, 1.0]])
    result = app.search("q", chunks, vectors, top_k=1)
    assert result[0]["page_no"] == 2

def test_answer_system_returns_answer_and_sources(monkeypatch):
    chunks = [{"page_no": 1, "text": "a"}, {"page_no": 2, "text": "b"}]
    vectors = np.array([[1.0, 0.0], [0.0, 1.0]])
    monkeypatch.setattr(app, "embed_text", lambda texts: [[0.0, 1.0]])
    monkeypatch.setattr(app, "ask_llm", lambda prompt: "fake answer")
    result = app.answer_system("q", chunks, vectors)
    assert result["answer"] == "fake answer"
    assert 2 in result["sources"]
```
Add 2 more of your own: `make_context` includes page numbers, and `make_answer_prompt` contains the question and the rules. For the API, `from fastapi.testclient import TestClient` and test the 400 and 404 cases (these need no model).

Checks:
- [ ] `pytest -q` passes with no Ollama running.
- [ ] Commit: "Add pytest tests"

## 8b: Cache embeddings
Idea: hash the file bytes (`hashlib.sha256`), and if `cache/<hash>.npy` and `cache/<hash>.json` exist, load the vectors and chunks instead of embedding again. Save with `np.save` and `json.dump`. Add `cache/` to `.gitignore`.

Checks:
- [ ] Second upload of the same PDF is much faster.
- [ ] A changed PDF gets a new hash and is embedded fresh.
- [ ] Commit: "Cache embeddings on disk"

## 8c: Error handling in the UI
In `ask`, catch exceptions around `answer_system` and return a clear message, such as "Could not reach the model. Is Ollama running?" Same for `load_pdf`.
- [ ] Stop Ollama, ask a question: you see the message, not a stack trace.

## 8d: README.md
Include: what it does (one paragraph), a flow diagram or list (upload, extract, chunk, embed, search, prompt, answer with pages), setup steps (install Python, install Ollama, `ollama pull nomic-embed-text` and your chat model, create a venv, `pip install -r requirements.txt`), how to run the UI and the API, a screenshot, your test results on big_report.pdf, and honest limitations (scanned PDFs not supported, small local models give weak summaries of long documents, answers depend on search finding the right chunk).

## 8e: requirements.txt
List only what you use: pymupdf, ollama, numpy, gradio, fastapi, uvicorn, python-multipart, pytest.
- [ ] In a fresh venv, `pip install -r requirements.txt` works and `python ui.py` starts.

## 8f: Final cleanup and release
- [ ] Delete hello.py.
- [ ] `.env`, `venv/`, `cache/` are in `.gitignore`, and `git status` shows no secrets.
- [ ] Settle the real values: chunk size, chat model, embedding model.
- [ ] Final commit, push, and tag: `git tag v1.0` and `git push --tags`.
- [ ] Open the GitHub page and check the README renders.

---

# Resume wording (adjust to what you really built)

Only keep a bullet if the feature exists and you can explain it.

* Built a PDF question-answering and summarisation app in Python using RAG: extracted text with PyMuPDF, split pages into [75 or 150]-word chunks tagged with page numbers, embedded them with Ollama (nomic-embed-text), and retrieved the top 5 chunks with cosine similarity in NumPy.
* Generated answers with a local LLM ([your model]) through Ollama, returning the source pages with every answer; tested on [N] PDFs with an average response time of [X] seconds.
* Implemented map-reduce summarisation so documents longer than the model's context window can be summarised.
* Built a Gradio web interface [and FastAPI endpoints for upload, question answering and summarisation]; added [N] pytest tests that run without a model [and on-disk embedding caching].

Tech stack: Python, PyMuPDF, NumPy, Ollama, Gradio [, FastAPI, Pytest], Git/GitHub

Say clearly that this is your own rebuild, based on ideas from the open-source pdfGPT project.

---

# Be ready to explain (practise each in 30 seconds)
1. What is RAG, and why not just paste the PDF into the model?
2. What is an embedding, and why does cosine similarity find relevant text?
3. Why chunk the text, and what happens with chunks that are too big or too small?
4. Why normalise vectors?
5. How do page numbers get into the answer?
6. How does map-reduce summarising work, and where does it fail?
7. What does the model do when the answer isn't in the PDF, and what stops it from guessing?
8. Why compute the embeddings once and keep them (state or cache)?
9. What does each API endpoint do, and which error codes do you return?
10. What would you improve next? (OCR for scanned PDFs, overlap between chunks, reduce in rounds, a bigger model, a vector database for many documents)

---

# Done means
- [ ] UI uploads, answers with sources, and summarises
- [ ] API works from /docs, with proper error codes
- [ ] `pytest -q` passes without Ollama
- [ ] README has setup, screenshot, results and limitations
- [ ] Everything is pushed and tagged v1.0
- [ ] You can explain all 10 questions above without looking
