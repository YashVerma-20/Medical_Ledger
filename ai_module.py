# ai_module.py
import os
from google import genai
from google.genai import types

# Load your API key from environment
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")
if not GEMINI_API_KEY:
    raise RuntimeError("❌ Please set the GEMINI_API_KEY environment variable")

# Initialize the client
client = genai.Client(api_key=GEMINI_API_KEY)

def explain_device(device_name: str, manufacturer: str, status: str) -> str:
    """
    Generate a short explanation or summary for a medical device
    given its name, manufacturer and status.
    """
    prompt = (
        f"Please provide a concise, professional explanation of the device \"{device_name}\" "
        f"manufactured by {manufacturer}, which currently has status \"{status}\". "
        "Use a tone suitable for a medical equipment ledger and avoid speculation."
    )

    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=[prompt],
        config=types.GenerateContentConfig(max_output_tokens=150)
    )

    return response.text.strip()


def chat_with_gemini(user_message: str, context: str = None) -> str:
    """
    General-purpose chatbot handler using Gemini for open-ended queries.
    `context` is an optional string of facts (e.g. database/device fields) that MUST be used as the only source of truth.
    """
    # Strong system-like instruction to reduce hallucination:
    system_instructions = (
        "You are MEDiBot, a concise, professional medical assistant. "
        "When provided with a context labelled 'FACTS:', you must only use those facts to answer and must not invent information. "
        "Keep answers short (2-4 sentences) and avoid suggesting diagnoses or treatment; instead, recommend contacting a qualified professional for clinical advice. "
        "If the user's request requires information not present in FACTS, say you don't have the information and suggest how to obtain it."
    )

    # Build prompt. If context provided, append the facts block that must be relied on.
    prompt_parts = [system_instructions]
    if context:
        prompt_parts.append("\nFACTS:\n" + context.strip())
        prompt_parts.append("\nUser question:\n" + user_message.strip())
    else:
        prompt_parts.append("\nUser question:\n" + user_message.strip())

    prompt = "\n\n".join(prompt_parts)

    try:
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=[prompt],
            config=types.GenerateContentConfig(max_output_tokens=200)
        )
        return response.text.strip()
    except Exception as e:
        # Bubble up the exception to caller to handle fallback
        raise
