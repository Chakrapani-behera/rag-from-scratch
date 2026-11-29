from app.models.search_response import SearchResponse


class PromptBuilder:
    """
    Builds prompts for the LLM using the retrieved context.
    """


    def build(
        self,
        query: str,
        search_response: SearchResponse,
    ) -> str:
        """
        Build the prompt sent to the LLM.

        Args:
            query:
                User question.

            search_response:
                Retrieved chunks.

        Returns:
            Complete prompt.
        """

        context_parts = []

        for result in search_response.results:

            context_parts.append(
                f"""
Source: {result.metadata.source}
Page: {result.metadata.page}

{result.text}
""".strip()
            )

        context = "\n\n----------------------\n\n".join(
            context_parts
        )

        return f"""

Context
=======

{context}

=======================

Question:
{query}

Answer:
""".strip()