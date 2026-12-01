"""Question answering with conversational memory (RAG Chatbot pipeline)."""
from config import chat
from vector_store import search_documents


def ask_agent(question, source=None, chat_history=None):
    documents = search_documents(question, n_results=4, source=source)
    if not documents:
        return "Sorry, I could not find relevant information in the study material."

    context = "\n\n".join(documents)

    history_text = ""
    if chat_history:
        recent = chat_history[-6:]
        formatted = []
        for msg in recent:
            role = "Student" if msg["role"] == "user" else "Assistant"
            formatted.append(f"{role}: {msg['content']}")
        history_text = "\n".join(formatted)

    prompt = f"""Answer the student's question using ONLY the study material below and the recent conversation history.
If the answer is not in the study material, say so clearly.
Explain in simple, clear language.

STUDY MATERIAL:
{context}

RECENT CONVERSATION:
{history_text if history_text else "No previous messages."}

CURRENT STUDENT QUESTION:
{question}
"""
    return chat("You are a helpful, conversational AI Study Assistant.", prompt, temperature=0.2)