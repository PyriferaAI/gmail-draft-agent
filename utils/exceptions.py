"""Custom exceptions for Gmail Draft Response Agent."""


class GmailAgentException(Exception):
    """Base exception for Gmail Agent errors."""
    pass


class GmailAPIError(GmailAgentException):
    """Raised when Gmail API operations fail."""
    pass


class GeminiAPIError(GmailAgentException):
    """Raised when Gemini API operations fail."""
    pass


class AuthenticationError(GmailAgentException):
    """Raised when authentication fails."""
    pass


class EmailProcessingError(GmailAgentException):
    """Raised when email processing fails."""
    pass


class StateManagementError(GmailAgentException):
    """Raised when state management operations fail."""
    pass


class ConfigurationError(GmailAgentException):
    """Raised when configuration is invalid or missing."""
    pass
