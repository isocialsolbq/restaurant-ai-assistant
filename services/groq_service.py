
from groq import Groq

from config.settings import (
    GROQ_API_KEY,
    GROQ_MODEL
)


# Create Groq client
def get_groq_client():

    if not GROQ_API_KEY:

        raise ValueError(
            "Groq API key is missing."
        )

    client = Groq(
        api_key=GROQ_API_KEY
    )

    return client


# Send messages to the LLM
def get_llm_response(messages):

    client = get_groq_client()

    response = client.chat.completions.create(
        model=GROQ_MODEL,
        messages=messages,
        temperature=0.2,
        max_completion_tokens=1024
    )

    return response.choices[0].message.content
