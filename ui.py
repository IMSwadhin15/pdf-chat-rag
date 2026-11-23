from gradio.components import fallback
from app import read_pdf, make_chunk, embed_chunks
import gradio as gr

def load_file(file_path):
    # 1. when nothing was uploaded
    if not file_path:
        return "Please upload a PDF first.", None

    # 2. process the PDF
    pages = read_pdf(file_path)
    chunks = make_chunk(pages)

    # 3. no text (scanned PDF)
    if not chunks:
        return "No text found. This may be scanned PDF.", None

    vectors = embed_chunks(chunks)

    # 4. Status message
    status = f"Loaded {len(pages)} pages, {len(vectors)} vectors"

    # 5. updating the state
    return status, {'chunks':chunks, "vectors":vectors}

with gr.Blocks() as demo:
    state = gr.State(None)                                        # hidden memory to store chunks and vectors
    file = gr.File(label="Upload PDF", file_types=[".pdf"])        # file upload box that only accepts PDFs
    btn = gr.Button("Process PDF")                                 # button to start processing
    status_msg = gr.Textbox(label="Status", interactive=False)     # read-only box to show status messages
    btn.click(load_file, inputs=file, outputs=[status_msg, state]) # when button clicked, run load_file and update status + state

if __name__ == "__main__":
    demo.launch()