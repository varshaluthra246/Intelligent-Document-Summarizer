import io
import os
import streamlit as st
from pypdf import PdfReader
from docx import Document
from google import genai
from google.genai import types

DEFAULT_MODEL = "gemini-2.5-flash"

def get_client():
    key = st.secrets.get("GEMINI_API_KEY", None)
    if not key:
        key = os.getenv("GEMINI_API_KEY")
    if not key:
        st.error("Gemini API key not found. Add GEMINI_API_KEY to .streamlit/secrets.toml.")
        st.stop()
    return genai.Client(api_key=key)

def generate(prompt, temperature=0.3, model=DEFAULT_MODEL):
    client = get_client()
    response = client.models.generate_content(
        model=model,
        contents=prompt,
        config=types.GenerateContentConfig(temperature=temperature)
    )
    return response.text or "The model returned an empty response."

def extract_text(uploaded_file):
    name = uploaded_file.name.lower()
    data = uploaded_file.getvalue()
    if name.endswith(".txt") or name.endswith(".md"):
        return data.decode("utf-8", errors="replace")
    if name.endswith(".pdf"):
        reader = PdfReader(io.BytesIO(data))
        return "\n\n".join(page.extract_text() or "" for page in reader.pages)
    if name.endswith(".docx"):
        doc = Document(io.BytesIO(data))
        return "\n".join(p.text for p in doc.paragraphs)
    raise ValueError("Supported formats: PDF, DOCX, TXT, MD.")

def file_uploader(label="Upload a document", key=None, types=None):
    return st.file_uploader(label, type=types or ["pdf", "docx", "txt", "md"], key=key)

def model_controls():
    with st.sidebar:
        st.markdown("### ⚙️ Model settings")
        model = st.text_input("Gemini model", value=DEFAULT_MODEL, help="Change this if your API account uses a different available model.")
        temperature = st.slider("Creativity", 0.0, 1.0, 0.3, 0.1)
        st.caption("Lower values generally produce more focused, consistent answers.")
    return model.strip(), temperature

def show_result(result, filename="ai_output.txt"):
    st.markdown("### ✨ AI result")
    st.markdown(result)
    st.download_button("⬇️ Download result", result, file_name=filename, mime="text/plain", use_container_width=True)

def page_header(number, title, subtitle, skills):
    st.set_page_config(page_title=title, page_icon="✨", layout="wide")
    st.markdown("""
    <style>
    .block-container{padding-top:2rem;max-width:1150px}
    .hero{padding:1.5rem 1.7rem;border-radius:18px;background:linear-gradient(120deg,#172554,#4338ca);color:white;margin-bottom:1.2rem}
    .hero h1{color:white;margin:0;font-size:2rem}
    .hero p{color:#e0e7ff;margin:.45rem 0 0}
    div[data-testid="stMetric"]{background:rgba(120,120,140,.08);padding:12px;border-radius:12px}
    </style>
    """, unsafe_allow_html=True)
    st.markdown(f'<div class="hero"><div>GENAI PROJECT {number:02d} · PROMPT ENGINEERING</div><h1>{title}</h1><p>{subtitle}</p></div>', unsafe_allow_html=True)
    st.caption("Skills demonstrated: " + " · ".join(skills))
