"""Question answering (RAG pipeline)."""
from config import chat
from vector_store import search_documents


def ask_agent(question, source=None):
    documents = search_documents(question, n_results=4, source=source)
    if not documents:
        return "Sorry, I could not find relevant information in the study material."

    context = "\n\n".join(documents)
    prompt = f"""Answer the student's question using ONLY the study material below.
If the answer is not in the study material, say so clearly.
Explain in simple language.

STUDY MATERIAL:
{context}

STUDENT QUESTION:
{question}
"""
    return chat("You are a helpful AI Study Assistant.", prompt, temperature=0.2)
