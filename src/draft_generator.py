"""Draft generation logic for email responses."""

import re
from typing import Dict
from html import unescape

from utils.logger import get_logger
from src.gemini_client import GeminiClient

logger = get_logger()


class DraftGenerator:
    """Generates draft email responses using Gemini LLM."""

    def __init__(self, gemini_client: GeminiClient):
        """
        Initialize draft generator.

        Args:
            gemini_client: Initialized Gemini client
        """
        self.gemini_client = gemini_client

    def generate_draft(self, email_data: Dict) -> str:
        """
        Generate a draft response for an email.

        Args:
            email_data: Dictionary with email details

        Returns:
            Draft response text
        """
        # Clean and prepare email data
        cleaned_data = self._prepare_email_data(email_data)

        # Generate draft using Gemini
        draft_text = self.gemini_client.generate_draft_response(cleaned_data)

        # Format the draft
        formatted_draft = self._format_draft(draft_text)

        return formatted_draft

    def _prepare_email_data(self, email_data: Dict) -> Dict:
        """
        Clean and prepare email data for processing.

        Args:
            email_data: Raw email data

        Returns:
            Cleaned email data
        """
        cleaned = email_data.copy()

        # Clean body text
        body = email_data.get('body', email_data.get('snippet', ''))
        cleaned['body'] = self._clean_email_body(body)

        # Extract sender name from email address
        from_field = email_data.get('from', '')
        cleaned['sender_name'] = self._extract_sender_name(from_field)

        return cleaned

    def _clean_email_body(self, body: str) -> str:
        """
        Clean email body text.

        Args:
            body: Raw email body

        Returns:
            Cleaned text
        """
        if not body:
            return ""

        # Remove HTML tags if present
        text = re.sub(r'<[^>]+>', '', body)

        # Unescape HTML entities
        text = unescape(text)

        # Remove excessive whitespace
        text = re.sub(r'\n\s*\n', '\n\n', text)
        text = re.sub(r' +', ' ', text)

        # Remove quoted text (lines starting with >)
        lines = text.split('\n')
        cleaned_lines = []
        in_quote = False

        for line in lines:
            stripped = line.strip()

            # Detect quote blocks
            if stripped.startswith('>'):
                in_quote = True
                continue

            # Check for common quote markers
            if any(marker in stripped.lower() for marker in [
                'on ', 'wrote:', '-- original message --', '-----'
            ]):
                in_quote = True

            if not in_quote:
                cleaned_lines.append(line)

        text = '\n'.join(cleaned_lines)

        # Limit length to avoid token limits
        max_chars = 3000
        if len(text) > max_chars:
            text = text[:max_chars] + "\n\n[Email truncated for processing]"

        return text.strip()

    def _extract_sender_name(self, from_field: str) -> str:
        """
        Extract sender name from email address field.

        Args:
            from_field: From field (e.g., "John Doe <john@example.com>")

        Returns:
            Sender name
        """
        if not from_field:
            return "Unknown"

        # Try to extract name from "Name <email>" format
        match = re.match(r'^(.+?)\s*<.+>$', from_field)
        if match:
            name = match.group(1).strip().strip('"\'')
            return name

        # If just email address, return the part before @
        match = re.match(r'^([^@]+)@', from_field)
        if match:
            return match.group(1).replace('.', ' ').title()

        return from_field

    def _format_draft(self, draft_text: str) -> str:
        """
        Format the draft response.

        Args:
            draft_text: Generated draft text

        Returns:
            Formatted draft
        """
        # Ensure proper spacing
        draft = draft_text.strip()

        # Ensure it doesn't start with excessive greetings
        # (Gemini should handle this, but just in case)
        draft = re.sub(r'^(Hi|Hello|Dear)\s+,?\s*\n+', r'\1,\n\n', draft)

        return draft

    def extract_sender_email(self, from_field: str) -> str:
        """
        Extract email address from From field.

        Args:
            from_field: From field (e.g., "John Doe <john@example.com>")

        Returns:
            Email address
        """
        if not from_field:
            return ""

        # Extract email from "Name <email>" format
        match = re.search(r'<(.+?)>', from_field)
        if match:
            return match.group(1).strip()

        # If it looks like an email, return as-is
        if '@' in from_field:
            return from_field.strip()

        return ""
