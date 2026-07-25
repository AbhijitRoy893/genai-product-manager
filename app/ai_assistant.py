"""
GenAI layer: wraps the Groq API to answer natural-language questions.

Improvements over the original prototype:
  - API key comes from environment config, never hardcoded.
  - The current product catalog is injected into the prompt as context,
    so the assistant gives grounded answers about *your* actual
    inventory instead of only generic knowledge (a lightweight form
    of retrieval-augmented prompting).
  - Network/API failures are caught and surfaced as a clean message
    instead of crashing the UI.
"""

import logging
from typing import List

from groq import APIError, Groq

from app.config import settings
from app.models import Product

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = (
    "You are a helpful electronics product assistant for a product "
    "management system. Answer questions about the store's catalog "
    "using the provided product list when relevant. If asked something "
    "outside the catalog, answer using general knowledge but stay concise "
    "and professional."
)


class AIAssistant:
    def __init__(self) -> None:
        settings.validate()
        self._client = Groq(api_key=settings.groq_api_key)

    def _build_context(self, products: List[Product]) -> str:
        if not products:
            return "The catalog is currently empty."
        lines = [f"- {p.name} (ID {p.product_id}): ₹{p.price:,.2f}" for p in products]
        return "Current catalog:\n" + "\n".join(lines)

    def ask(self, query: str, products: List[Product]) -> str:
        if not query or not query.strip():
            return "Please enter a question."

        context = self._build_context(products)
        try:
            response = self._client.chat.completions.create(
                model=settings.groq_model,
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "system", "content": context},
                    {"role": "user", "content": query.strip()},
                ],
                temperature=0.4,
                max_tokens=600,
            )
            return response.choices[0].message.content
        except APIError as exc:
            logger.exception("Groq API error")
            return f"AI request failed: {exc.message if hasattr(exc, 'message') else exc}"
        except Exception:
            logger.exception("Unexpected error calling Groq API")
            return "Something went wrong while contacting the AI assistant. Please try again."
