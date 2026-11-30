"""AI Study Assistant - Streamlit app."""
import streamlit as st

from config import get_client
from pdf_reader import extract_text_from_pdf, split_text
from vector_store import add_documents, clear_all, count, delete_source, list_sources
from agent import ask_agent
from summarizer import generate_summary
from quiz import generate_quiz

st.set_page_config(page_title="AI Study Assistant", page_icon="📚", layout="wide")

# Check API key early
try:
    get_client()
except RuntimeError as e:
    st.error(str(e))
    st.stop()

st.title("📚 AI Study Assistant")
st.write("Upload your study PDF, then ask questions, generate summaries and create quizzes.")

# ---------------- Sidebar ----------------
with st.sidebar:
    st.header("📄 Study Material")
    uploaded_file = st.file_uploader("Upload your PDF", type=["pdf"])

    if uploaded_file and st.button("Process PDF", use_container_width=True):
        try:
            with st.spinner("Processing PDF..."):
                text = extract_text_from_pdf(uploaded_file)
                if not text.strip():
                    st.error("No text found. Scanned (image-only) PDFs are not supported.")
                else:
                    chunks = split_text(text)
                    n = add_documents(chunks, uploaded_file.name)
                    st.success(f"Processed {n} chunks from {uploaded_file.name}")
        except Exception as e:
            st.error(f"Could not process PDF: {e}")

    st.divider()
    sources = list_sources()
    selected = None
    if sources:
        choice = st.selectbox("Search in", ["All documents"] + sources)
        selected = None if choice == "All documents" else choice

        if selected and st.button("🗑 Delete this PDF", use_container_width=True):
            delete_source(selected)
            st.rerun()
        if st.button("🗑 Clear everything", use_container_width=True):
            clear_all()
            st.rerun()
    else:
        st.info("No PDF processed yet.")

# ---------------- Tabs ----------------
tab1, tab2, tab3 = st.tabs(["💬 Ask Question", "📝 Summary", "❓ Quiz"])


def ready():
    if count() == 0:
        st.warning("Please upload and process a PDF first.")
        return False
    return True


with tab1:
    st.header("Ask a Question")
    question = st.text_input("Enter your question", placeholder="Example: What is Artificial Intelligence?")
    if st.button("Ask AI"):
        if not question.strip():
            st.warning("Please enter a question.")
        elif ready():
            try:
                with st.spinner("AI is thinking..."):
                    answer = ask_agent(question, selected)
                st.subheader("🤖 AI Answer")
                st.write(answer)
            except Exception as e:
                st.error(f"Error: {e}")

with tab2:
    st.header("Generate Summary")
    topic = st.text_input("Enter topic", placeholder="Example: Machine Learning")
    if st.button("Generate Summary"):
        if not topic.strip():
            st.warning("Please enter a topic.")
        elif ready():
            try:
                with st.spinner("Generating summary..."):
                    summary = generate_summary(topic, selected)
                st.subheader("📝 Summary")
                st.write(summary)
            except Exception as e:
                st.error(f"Error: {e}")

with tab3:
    st.header("Generate Quiz")
    quiz_topic = st.text_input("Enter quiz topic", placeholder="Example: Neural Network")
    number = st.slider("Number of questions", 1, 10, 5)
    if st.button("Generate Quiz"):
        if not quiz_topic.strip():
            st.warning("Please enter a topic.")
        elif ready():
            try:
                with st.spinner("Generating quiz..."):
                    quiz = generate_quiz(quiz_topic, number, selected)
                st.subheader("❓ Quiz")
                st.write(quiz)
            except Exception as e:
                st.error(f"Error: {e}")
