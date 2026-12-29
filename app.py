import pickle
import streamlit as st
from summarizer import MODEL
from sources import fetch, pdf

st.set_page_config(page_title="Briefly | Text summarizer",page_icon="📖")
st.markdown("**:teal[BRIEFLY]**  /  READING TOOLS")
st.title("Text summarizer")
st.write("Pull key sentences from an article, document or passage. Original wording stays intact.")
with st.container(border=True):
    source = st.radio("Source",["Article URL","PDF upload","Paste text"],horizontal=True)
    if source == "Article URL":
        value = st.text_input("Public article or PDF link",placeholder="https://example.org/article")
    elif source == "PDF upload":
        value = st.file_uploader("Select a searchable PDF · 15 MB maximum",type=["pdf"])
    else:
        value = st.text_area("Your text",height=180)
    count = st.slider("Maximum key points",3,10,5)
    run = st.button("Summarize",type="primary",use_container_width=True)
key = (source,getattr(value,'file_id',value),count)
if st.session_state.get('last') != key or run:
    st.session_state.pop('result',None)
    st.session_state.last = key
if run:
    try:
        if not value:
            raise ValueError("Add a source first.")
        with st.spinner("Reading and ranking sentences…"):
            text = fetch(value) if source=="Article URL" else pdf(value.getvalue()) if source=="PDF upload" else value
            if len(text)>500000:
                raise ValueError("Use a shorter section under 500,000 characters.")
            model = pickle.loads(MODEL.read_bytes())
            points = model.predict(text,count)
            if not points:
                raise ValueError("No readable article found. Try pasting the text.")
            st.session_state.result = (text,points)
    except ValueError as error:
        st.warning(str(error))
    except Exception:
        st.error("Could not read this source. Check the link or PDF, or paste the text directly.")
if 'result' in st.session_state:
    text,points = st.session_state.result
    st.subheader("Key points")
    st.caption(f"{len(text.split()):,} source words  →  {sum(len(p.split()) for p in points):,} summary words")
    for point in points:
        st.text("•  "+point)
    st.download_button("Download summary", '\n\n'.join('• '+p for p in points),'summary.txt','text/plain')
    with st.expander("Review source text"):
        st.text(text)
