
import os
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")
model = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")

client = genai.Client(api_key=api_key) if api_key else None


def generate_response(user_message, context="", instructions=""):
    """Generate responses using Google Gemini."""

    if client is None:
        return "GEMINI_API_KEY is missing. Please configure your .env file."

    system_prompt = f"""
    You are a helpful and professional AI assistant.

    CUSTOM CHATBOT INSTRUCTIONS:
    {instructions}

    KNOWLEDGE BASE:
    {context}

    Use the knowledge base whenever relevant.
    Do not invent information.
    If information is unavailable, say so clearly.
    """

    try:
        response = client.models.generate_content(
            model=model,
            contents=user_message,
            config=types.GenerateContentConfig(
                system_instruction=system_prompt,
                temperature=0.3
            )
        )

        return response.text or "I could not generate a response."

    except Exception as error:
        return f"An error occurred: {error}"
