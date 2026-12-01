"""AI Study Assistant - Streamlit RAG Chatbot & Study App."""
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

# Initialize chat history
if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "assistant", "content": "Hello! Upload and process your study PDF from the sidebar, then ask me anything about it."}
    ]

st.title("📚 AI Study Assistant")
st.write("Chat with your study PDF, generate summaries, and create interactive quizzes.")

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
            st.session_state.messages = [
                {"role": "assistant", "content": "All documents and chat history cleared. Upload a new PDF to start!"}
            ]
            st.rerun()
    else:
        st.info("No PDF processed yet.")

# ---------------- Tabs ----------------
tab1, tab2, tab3 = st.tabs(["🤖 AI Study Chatbot", "📝 Summary", "❓ Quiz"])


def ready():
    if count() == 0:
        st.warning("Please upload and process a PDF first from the left sidebar.")
        return False
    return True


with tab1:
    col1, col2 = st.columns([5, 1])
    with col1:
        st.subheader("Chat with your Study Material")
    with col2:
        if st.button("🧹 Clear Chat", use_container_width=True):
            st.session_state.messages = [
                {"role": "assistant", "content": "Chat cleared! Ask me a new question about your PDF."}
            ]
            st.rerun()

    # Display chat messages
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    # Chat input box at the bottom
    if prompt := st.chat_input("Ask a question about your PDF..."):
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        if ready():
            with st.chat_message("assistant"):
                try:
                    with st.spinner("Thinking..."):
                        answer = ask_agent(prompt, selected, st.session_state.messages[:-1])
                    st.markdown(answer)
                    st.session_state.messages.append({"role": "assistant", "content": answer})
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