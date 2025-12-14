import os
from openai import OpenAI
api_key = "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"

client = OpenAI(
    base_url="https://router.huggingface.co/v1",
    api_key=os.environ["api_key"],
)

completion = client.chat.completions.create(
    model="meta-llama/Llama-3.1-8B-Instruct:cerebras",
    messages=[
        {
            "role": "user",
            "content": "What is the capital of France?"
        }
    ],
)

print(completion.choices[0].message)