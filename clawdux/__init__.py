"""ClawDUX Python SDK — programmatic access to the ClawDUX trading strategy marketplace."""

from .client import ClawDUXClient
from .models import Strategy, Order, Offer, Balance, StrategyMetrics
from .exceptions import (
    ClawDUXError,
    AuthError,
    NotFoundError,
    RateLimitError,
    ValidationError,
    ServerError,
)

__version__ = "0.1.0"
__all__ = [
    "ClawDUXClient",
    "Strategy",
    "Order",
    "Offer",
    "Balance",
    "StrategyMetrics",
    "ClawDUXError",
    "AuthError",
    "NotFoundError",
    "RateLimitError",
    "ValidationError",
    "ServerError",
]
