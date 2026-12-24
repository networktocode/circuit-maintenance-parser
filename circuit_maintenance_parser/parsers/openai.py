"""OpenAI Parser."""

import json
import logging
import os
from importlib.util import find_spec
from typing import List, Optional

from circuit_maintenance_parser.parser import LLM

logger = logging.getLogger(__name__)

_HAS_OPENAI = find_spec("openai") is not None


class OpenAIParser(LLM):
    """Notifications Parser powered by OpenAI ChatGPT."""

    def get_llm_response(self, content) -> Optional[List]:
        """Get LLM processing from OpenAI."""
        if not _HAS_OPENAI:
            raise ImportError("openai extra is required to use OpenAIParser.")

        # Startup cost: openai is slow to import and is only needed when the LLM fallback is configured.
        from openai import OpenAI  # type: ignore  # pylint: disable=import-outside-toplevel

        client = OpenAI(api_key=os.getenv("PARSER_OPENAI_API_KEY"))
        model = os.getenv("PARSER_OPENAI_MODEL", "gpt-6-luna")
        try:
            response = client.chat.completions.create(
                model=model,
                messages=[
                    {  # type: ignore
                        "role": "system",
                        "content": self.llm_question,
                    },
                    {  # type: ignore
                        "role": "user",
                        "content": content,
                    },
                ],
            )

        # TODO: Maybe asking again about the generated response could refine it

        except Exception as err:  # pylint: disable=broad-exception-caught
            logger.error(err)
            return None

        # Store the token usage information
        if hasattr(response, "usage") and hasattr(response.usage, "total_tokens"):
            self.tokens_used = response.usage.total_tokens

        logger.info("Used OpenAI tokens: %s", response.usage)
        generated_text = response.choices[0].message.content
        logger.info("Response from LLM: %s", generated_text)
        try:
            return json.loads(generated_text)  # type: ignore
        except ValueError as err:
            logger.error(err)
            return None
