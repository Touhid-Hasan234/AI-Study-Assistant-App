"""MCQ quiz generation."""
from config import chat
from vector_store import search_documents


def generate_quiz(topic, number_of_questions=5, source=None):
    documents = search_documents(topic, n_results=6, source=source)
    if not documents:
        return "No relevant study material was found."

    context = "\n\n".join(documents)
    prompt = f"""Create {number_of_questions} MCQ questions using ONLY the study material below.

TOPIC: {topic}

STUDY MATERIAL:
{context}

For each question use this format:

**Q1. Question text**
A) ...
B) ...
C) ...
D) ...

**Correct Answer:** X
**Explanation:** ...

Make the questions suitable for students.
"""
    return chat("You are an educational quiz generator.", prompt, temperature=0.5)
