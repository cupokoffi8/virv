from groq import AsyncGroq

from config import GROQ_API_KEY
from personality import SYSTEM_PROMPT

# Initialize the Groq client
client = AsyncGroq(api_key=GROQ_API_KEY)

# Select the AI model
MODEL = "openai/gpt-oss-20b"


async def get_ai_response(user_message, history=None):
    """
    Send a message to Groq and return Vegeta's response.

    history contains previous messages from the current session.
    """

    # Start with Vegeta's personality instructions
    messages = [
        {
            "role": "system",
            "content": SYSTEM_PROMPT
        }
    ]

    # Include previous conversation messages
    if history:
        messages.extend(history)

    # Add the latest user message
    messages.append({
        "role": "user",
        "content": user_message
    })

    # Request a response from Groq
    response = await client.chat.completions.create(
        model=MODEL,
        messages=messages,
        temperature=0.8,
        max_completion_tokens=300
    )

    return response.choices[0].message.content