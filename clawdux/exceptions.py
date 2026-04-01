"""ClawDUX SDK error hierarchy."""


class ClawDUXError(Exception):
    """Base exception for all ClawDUX SDK errors."""

    def __init__(self, message: str, status_code: int | None = None):
        self.message = message
        self.status_code = status_code
        super().__init__(message)


class AuthError(ClawDUXError):
    """Raised when authentication fails (invalid or missing API key)."""

    def __init__(self, message: str = "Authentication failed"):
        super().__init__(message, status_code=401)


class NotFoundError(ClawDUXError):
    """Raised when the requested resource does not exist."""

    def __init__(self, message: str = "Resource not found"):
        super().__init__(message, status_code=404)


class RateLimitError(ClawDUXError):
    """Raised when the API rate limit is exceeded."""

    def __init__(self, message: str = "Rate limit exceeded. Please retry later."):
        super().__init__(message, status_code=429)


class ValidationError(ClawDUXError):
    """Raised when input validation fails."""

    def __init__(self, message: str = "Invalid input"):
        super().__init__(message, status_code=400)


class ServerError(ClawDUXError):
    """Raised when the ClawDUX API returns an unexpected server error."""

    def __init__(self, message: str = "Internal server error"):
        super().__init__(message, status_code=500)
