import logging
from typing import AsyncGenerator, Generator

# from google import genai
import google.generativeai as genai
from django.conf import settings
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)


class GeminiModel:
    def __init__(self):
        """Initialize Gemini model with API key from Django settings."""

        api_key = getattr(settings, "GEMINI_API_KEY", None)

        if not api_key:
            raise ValueError(
                "GEMINI_API_KEY not found in Django settings. "
                "Please add GEMINI_API_KEY to your settings.py file."
            )
        self.model = genai.GenerativeModel("gemini-2.0-flash-exp")
        logger.info("Gemini model initialized successfully")

    def invoke(self, message: str) -> str:
        """Send a message to gemini and get the response

        Keyword arguments:
            message -- User message.
        Return:
            str: Gemini AI response
        """

        try:
            response = self.model.generate_content(message, stream=True)
            return response.text
        except Exception as e:
            logger.error(f"Error from the gemini: {e}")
            return "Something went wrong, plese try again."

    # def invoke_stream(self, message: str) -> Generator[str, None, None]:
    #     """
    #     Send a message to Gemini and get streaming response.
    #     Yields chunks of text as they are generated.

    #     Args:
    #         message: User's message

    #     Yields:
    #         str: Chunks of AI response text
    #     """
    #     try:
    #         # Generate content with streaming enabled
    #         response = self.model.generate_content(message, stream=True)

    #         # Yield each chunk as it arrives
    #         for chunk in response:
    #             if chunk.text:
    #                 yield chunk.text

    #         # async for event in response.stream():
    #         #     if hasattr(event, "text") and event.text:
    #         #         yield event.text

    #     except Exception as e:
    #         logger.error(f"Error from Gemini streaming: {e}")
    #         yield "Something went wrong, please try again."

    async def invoke_stream(self, message: str) -> AsyncGenerator[str, None]:
        """
        Send a message to Gemini and get streaming response.
        Yields chunks of text as they are generated.

        Args:
            message: User's message

        Yields:
            str: Chunks of AI response text
        """
        try:
            # Generate content with streaming enabled
            response = await self.model.generate_content_async(message, stream=True)

            # Yield each chunk as it arrives
            async for chunk in response:
                if chunk.text:
                    yield chunk.text

        except Exception as e:
            logger.error(f"Error from Gemini streaming: {e}")
            yield "Something went wrong, please try again."
