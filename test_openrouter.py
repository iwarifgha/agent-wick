import os

from dotenv import load_dotenv
from openrouter import OpenRouter

load_dotenv()

api_key = os.getenv("OPENROUTER_KEY")
model = os.getenv("OPENROUTER_MODEL")

if not api_key:
    raise ValueError("OPENROUTER_API_KEY is missing!")

client = OpenRouter(api_key=api_key)

with client:
    response = client.chat.send(
        model=model,
        messages=[
            {
                "role": "user",
                "content": "Explain what an AI agent is in two sentences."
            }
        ]
    )

    print(response.choices[0].message.content)