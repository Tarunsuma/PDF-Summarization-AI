import streamlit as st
import pdfplumber
from transformers import pipeline
from fpdf import FPDF

# Load summarizer
summarizer = pipeline("summarization", model="facebook/bart-large-cnn")

# Function to split text into manageable chunks
def split_text(text, max_tokens=1000):
    paragraphs = text.split('\n')
    chunks = []
    current_chunk = ""

    for para in paragraphs:
        if len(current_chunk) + len(para) < max_tokens:
            current_chunk += " " + para
        else:
            chunks.append(current_chunk.strip())
            current_chunk = para
    if current_chunk:
        chunks.append(current_chunk.strip())
    return chunks

# Function to summarize all chunks
def summarize_large_text(text, max_len, min_len):
    chunks = split_text(text)
    summary_parts = []
    for i, chunk in enumerate(chunks):
        st.info(f"Summarizing chunk {i+1} of {len(chunks)}...")
        summary = summarizer(chunk, max_length=max_len, min_length=min_len, do_sample=False)[0]['summary_text']
        summary_parts.append(summary)
    return "\n\n".join(summary_parts)

# Download PDF
def generate_pdf(summary_text):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.set_font("Arial", size=12)
    for line in summary_text.split('\n'):
        pdf.multi_cell(0, 10, line)
    pdf.output("summary_output.pdf")

# Streamlit UI
st.title("BEL Summarizer")
uploaded_file = st.file_uploader("Upload a PDF book", type=["pdf"])

length_option = st.selectbox("Choose summary length:", ["Short", "Medium", "Long"])

length_settings = {
    "Short": (60, 30),
    "Medium": (120, 60),
    "Long": (200, 100)
}

if uploaded_file:
    with pdfplumber.open(uploaded_file) as pdf:
        raw_text = ''
        for page in pdf.pages:
            raw_text += page.extract_text() + '\n'

    st.success("PDF loaded. Ready to summarize.")

    if st.button("Summarize Book"):
        max_len, min_len = length_settings[length_option]
        summary = summarize_large_text(raw_text, max_len, min_len)
        st.subheader("📄 Summary:")
        st.text_area("Full Summary", summary, height=300)

        if st.button("Download Summary as PDF"):
            generate_pdf(summary)
            with open("summary_output.pdf", "rb") as f:
                st.download_button("📥 Click to download PDF", f, "summary.pdf")

