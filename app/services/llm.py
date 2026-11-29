from groq import Groq

from app.core.config import settings
from app.core.logger import logger


class LLMService:
    """
    Service responsible for interacting with Groq.
    """

    def __init__(self) -> None:
        self.client = Groq(
            api_key=settings.GROQ_API_KEY,
        )

    def generate(
        self,
        prompt: str,
    ) -> str:
        """
        Generate a response from the LLM.
        """

        if not prompt.strip():
            raise ValueError("Prompt cannot be empty.")

        logger.info("Sending prompt to Groq.")

        try:
            response = self.client.chat.completions.create(
                model=settings.LLM_MODEL,
                messages=[
                    {
                        "role": "system",
                        "content": settings.SYSTEM_PROMPT,
                    },
                    {
                        "role": "user",
                        "content": prompt,
                    },
                ],
                temperature=settings.LLM_TEMPERATURE,
                max_tokens=settings.LLM_MAX_TOKENS,
            )

            answer = response.choices[0].message.content

            if answer is None:
                raise ValueError("LLM returned an empty response.")

            logger.info("Received response from Groq.")

            return answer.strip()

        except Exception:
            logger.exception(
                "Failed to generate response."
            )
            raise