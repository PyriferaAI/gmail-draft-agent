"""Gemini LLM client for draft response generation."""

from typing import Dict
import google.generativeai as genai

from utils.logger import get_logger
from utils.exceptions import GeminiAPIError
from config.prompts import get_draft_prompt

logger = get_logger()


class GeminiClient:
    """Client for interacting with Google Gemini LLM."""

    def __init__(self, api_key: str, model_name: str = 'gemini-pro',
                 temperature: float = 0.7, max_tokens: int = 1024):
        """
        Initialize Gemini client.

        Args:
            api_key: Gemini API key
            model_name: Model name to use
            temperature: Temperature for generation (0.0-1.0)
            max_tokens: Maximum tokens to generate
        """
        self.api_key = api_key
        self.model_name = model_name
        self.temperature = temperature
        self.max_tokens = max_tokens
        self.model = None

    def initialize(self):
        """Initialize the Gemini API and model."""
        if not self.api_key:
            raise GeminiAPIError("Gemini API key is required")

        try:
            logger.info("Initializing Gemini API...")
            genai.configure(api_key=self.api_key)

            # Configure generation parameters
            generation_config = {
                'temperature': self.temperature,
                'max_output_tokens': self.max_tokens,
            }

            # Configure safety settings (allow most content for draft generation)
            safety_settings = [
                {
                    "category": "HARM_CATEGORY_HARASSMENT",
                    "threshold": "BLOCK_NONE"
                },
                {
                    "category": "HARM_CATEGORY_HATE_SPEECH",
                    "threshold": "BLOCK_NONE"
                },
                {
                    "category": "HARM_CATEGORY_SEXUALLY_EXPLICIT",
                    "threshold": "BLOCK_NONE"
                },
                {
                    "category": "HARM_CATEGORY_DANGEROUS_CONTENT",
                    "threshold": "BLOCK_NONE"
                }
            ]

            self.model = genai.GenerativeModel(
                model_name=self.model_name,
                generation_config=generation_config,
                safety_settings=safety_settings
            )

            logger.info(f"Gemini model initialized: {self.model_name}")

        except Exception as e:
            logger.error(f"Failed to initialize Gemini API: {e}")
            raise GeminiAPIError(f"Failed to initialize Gemini: {e}")

    def generate_draft_response(self, email_data: Dict) -> str:
        """
        Generate a draft response for an email.

        Args:
            email_data: Dictionary containing email details
                       (subject, body, from, date, etc.)

        Returns:
            Generated draft response text
        """
        if not self.model:
            raise GeminiAPIError("Gemini model not initialized. Call initialize() first.")

        try:
            # Build prompt from template
            prompt = get_draft_prompt(email_data)

            logger.debug(f"Generating draft for email: {email_data.get('subject', 'Unknown')}")

            # Generate response
            response = self.model.generate_content(prompt)

            if not response or not response.text:
                raise GeminiAPIError("Gemini returned empty response")

            draft_text = response.text.strip()

            logger.info(f"Generated draft response ({len(draft_text)} chars)")
            logger.debug(f"Draft preview: {draft_text[:100]}...")

            return draft_text

        except Exception as e:
            logger.error(f"Failed to generate draft: {e}")
            raise GeminiAPIError(f"Draft generation failed: {e}")

    def test_connection(self) -> bool:
        """
        Test the Gemini API connection.

        Returns:
            True if connection is successful
        """
        try:
            if not self.model:
                self.initialize()

            # Simple test prompt
            response = self.model.generate_content("Say 'Hello'")

            if response and response.text:
                logger.info("Gemini API connection test successful")
                return True

            return False

        except Exception as e:
            logger.error(f"Gemini API connection test failed: {e}")
            return False
