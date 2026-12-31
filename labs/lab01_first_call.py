"""Lab 1: one stateless call to the deployed model."""

from carecompanion.config import settings
from carecompanion.foundry import openai_client

response = openai_client().responses.create(
    model=settings().chat_model,
    input="In two sentences, what does a hospital care coordinator do?",
)
print(response.output_text)
