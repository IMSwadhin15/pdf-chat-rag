from app import read_pdf, make_chunk, embed_chunks, answer_system, summarise_pdf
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

def ask(question, state):
    # if state is empty
    if not state:
        return "Please upload a PDF and process it", ""

    # if only spaces
    question = question.strip() if question else ""
    # if no questions
    if not question:
        return "Please type a question", ""
    
    result = answer_system(question, state["chunks"], state["vectors"])
    pages = ", ".join(str(p) for p in result["sources"])

    # for no answer, won't give any random page no, but blank string
    if "Not found" in result["answer"]:
        return result["answer"], ""

    return result["answer"], f"Pages: {pages}"

def summariser(state):
    if not state:
        return "Please upload a PDF and process it"

    return summarise_pdf(state["chunks"], grp_size = 10)

with gr.Blocks() as demo:
    # to take pdf
    state = gr.State(None)                                        # hidden memory to store chunks and vectors
    file = gr.File(label="Upload PDF", file_types=[".pdf"])        # file upload box that only accepts PDFs
    btn = gr.Button("Process PDF")                                 # button to start processing
    status_msg = gr.Textbox(label="Status", interactive=False)     # read-only box to show status messages
    btn.click(load_file, inputs=file, outputs=[status_msg, state]) # when button clicked, run load_file and update status + state

    # to ask question
    question = gr.Textbox(label="Question")
    answer_box = gr.Textbox(label="Answer", interactive=False)
    source_box = gr.Textbox(label="Sources", interactive=False)
    ask_btn = gr.Button("Ask")
    ask_btn.click(ask, inputs=[question, state], outputs=[answer_box, source_box])

    # add summeriser
    summary = gr.Textbox(label="Summary", lines=8, interactive=False)
    summary_btn = gr.Button("Summaraise")
    summary_btn.click(summariser, inputs=[state], outputs=summary)


if __name__ == "__main__":
    demo.launch()