import streamlit as st
from common import page_header, model_controls, file_uploader, extract_text, generate, show_result

page_header(2, "Intelligent Document Summarizer",
            "Turn lengthy reports and documents into concise, readable summaries and actionable takeaways.",
            ["Role prompting", "Length constraints", "Structured output"])
model, temp = model_controls()
uploaded = file_uploader("Upload document to summarize (PDF / DOCX / TXT)")
c1, c2, c3 = st.columns(3)
with c1: style = st.selectbox("Summary type", ["Executive summary", "Detailed summary", "Bullet-point summary", "Key takeaways"])
with c2: length = st.selectbox("Length", ["Very short (2–3 lines)", "Short (one paragraph)", "Medium (5–8 bullets)", "Detailed"])
with c3: language = st.selectbox("Language", ["Same as source", "Simple English", "Hindi"])
focus = st.text_input("Optional focus area", placeholder="e.g. financial performance, risks, decisions")
if uploaded:
    try:
        text = extract_text(uploaded)
        st.success(f"Loaded {uploaded.name} · {len(text):,} characters")
        with st.expander("Preview extracted text"): st.text(text[:5000])
    except Exception as e: st.error(str(e)); text = ""
else: text = ""
if st.button("📝 Generate summary", type="primary", use_container_width=True):
    if not text.strip(): st.warning("Upload a document containing extractable text.")
    else:
        prompt = f"""You are an expert document analyst. Summarize the source faithfully.
Summary type: {style}
Requested length: {length}
Language: {language}
Focus: {focus or "Cover the most important points"}
Instructions:
- Use clear, simple vocabulary.
- Preserve important names, dates, figures and conclusions.
- Do not introduce information absent from the source.
- Distinguish facts from recommendations or opinions.
- If the document is incomplete or unclear, mention the limitation.
Begin with the heading: "Summary"
SOURCE DOCUMENT:
{text}"""
        with st.spinner("Analyzing document…"):
            try: show_result(generate(prompt, temp, model), "document_summary.txt")
            except Exception as e: st.error(f"Generation failed: {e}")
