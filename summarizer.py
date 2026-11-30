"""Topic summary generation."""
from config import chat
from vector_store import search_documents


def generate_summary(topic, source=None):
    documents = search_documents(topic, n_results=6, source=source)
    if not documents:
        return "No relevant study material was found."

    context = "\n\n".join(documents)
    prompt = f"""Create a simple study summary using ONLY the study material below.

TOPIC: {topic}

STUDY MATERIAL:
{context}

Include:
1. Main concept
2. Important points
3. Key terms
4. Short conclusion

Use easy language.
"""
    return chat("You are an expert study assistant.", prompt, temperature=0.3)
