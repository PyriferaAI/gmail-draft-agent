"""Prompt templates for Gemini LLM draft generation."""

DRAFT_RESPONSE_PROMPT = """You are an AI assistant helping to draft professional email responses.

Email Details:
From: {sender}
Subject: {subject}
Date: {date}

Email Body:
{body}

Task: Generate a professional, contextually appropriate draft response to this email.

Guidelines:
- Be concise and clear
- Match the tone of the original email (formal/casual)
- Address all questions or points raised in the email
- Be polite and professional
- Do not make commitments or promises without explicit user approval
- If the email requires specific information you don't have, draft a response asking for clarification or indicating you'll get back to them
- Do not include a signature block (the user will add their own)
- Write only the email body content, no subject line

Draft Response:
"""


def get_draft_prompt(email_data: dict) -> str:
    """
    Generate a prompt for draft response generation.

    Args:
        email_data: Dictionary containing email details

    Returns:
        Formatted prompt string
    """
    return DRAFT_RESPONSE_PROMPT.format(
        sender=email_data.get('from', 'Unknown'),
        subject=email_data.get('subject', '(No Subject)'),
        date=email_data.get('date', ''),
        body=email_data.get('body', email_data.get('snippet', ''))
    )
