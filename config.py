"""Shared configuration and Google Gemini helper functions."""
import os

from dotenv import load_dotenv
from google import genai
from google.genai import types

# Load .env before anything else uses the API key
load_dotenv()

CHAT_MODEL = "gemini-3.8-flash"

_client = None


def get_client():
    """Create the Gemini client lazily (after .env is loaded)."""
    global _client
    if _client is None:
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key or api_key == "your_api_key_here":
            raise RuntimeError(
                "OPENAI_API_KEY not found. Please set it in the .env file."
            )
        _client = genai.Client(api_key=api_key)
    return _client


def chat(system_prompt, user_prompt, temperature=0.2):
    """Send a chat request and return the text reply."""
    response = get_client().models.generate_content(
        model=CHAT_MODEL,
        contents=user_prompt,
        config=types.GenerateContentConfig(
            system_instruction=system_prompt,
            temperature=temperature,
        ),
    )
    return response.text