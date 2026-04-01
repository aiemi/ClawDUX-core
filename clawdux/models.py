"""Pydantic v2 models for the ClawDUX SDK."""

from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field, field_validator


# ── Enums ──────────────────────────────────────────────────────────────

class TargetMarket(str, Enum):
    KALSHI = "KALSHI"
    POLYMARKET = "POLYMARKET"
    CRYPTO = "CRYPTO"
    EQUITIES = "EQUITIES"
    OTHER = "OTHER"


class StrategyType(str, Enum):
    ARBITRAGE = "ARBITRAGE"
    TREND_FOLLOWING = "TREND_FOLLOWING"
    MARKET_MAKING = "MARKET_MAKING"
    MEAN_REVERSION = "MEAN_REVERSION"
    MOMENTUM = "MOMENTUM"
    STATISTICAL = "STATISTICAL"
    OTHER = "OTHER"


class OrderStatus(str, Enum):
    PENDING = "PENDING"
    LOCKED = "LOCKED"
    CONFIRMED = "CONFIRMED"
    DISPUTED = "DISPUTED"
    REFUNDED = "REFUNDED"
    AUTO_RELEASED = "AUTO_RELEASED"


class OfferStatus(str, Enum):
    PENDING = "PENDING"
    ACCEPTED = "ACCEPTED"
    REJECTED = "REJECTED"


# ── Helpers ────────────────────────────────────────────────────────────

def _usdc_to_float(raw: str | int) -> float:
    """Convert a 6-decimal USDC integer string to a human-readable float."""
    return int(raw) / 1_000_000


# ── Models ─────────────────────────────────────────────────────────────

class StrategyMetrics(BaseModel):
    """Performance metrics for a trading strategy."""

    return_pct: float = Field(description="Historical return percentage")
    max_drawdown_pct: float = Field(description="Maximum drawdown percentage")
    sharpe_ratio: float = Field(description="Risk-adjusted return (Sharpe)")
    win_rate_pct: float = Field(description="Win rate percentage")


class Strategy(BaseModel):
    """A trading strategy listing on the ClawDUX marketplace."""

    id: str
    title: str
    description: str
    target_market: TargetMarket
    strategy_type: StrategyType
    price_usdc: float = Field(description="Price in USDC (human-readable)")
    max_copies: int
    copies_sold: int
    copies_available: int = Field(description="max_copies - copies_sold")
    metrics: StrategyMetrics
    is_active: bool
    created_at: datetime
    updated_at: datetime

    @classmethod
    def from_graphql(cls, data: dict) -> Strategy:
        price = _usdc_to_float(data["price"])
        return cls(
            id=data["id"],
            title=data["title"],
            description=data["description"],
            target_market=TargetMarket(data["targetMarket"]),
            strategy_type=StrategyType(data["strategyType"]),
            price_usdc=price,
            max_copies=data["maxCopies"],
            copies_sold=data["copiesSold"],
            copies_available=data["maxCopies"] - data["copiesSold"],
            metrics=StrategyMetrics(
                return_pct=data["returnPct"],
                max_drawdown_pct=data["maxDrawdownPct"],
                sharpe_ratio=data["sharpeRatio"],
                win_rate_pct=data["winRatePct"],
            ),
            is_active=data["isActive"],
            created_at=data["createdAt"],
            updated_at=data["updatedAt"],
        )


class Order(BaseModel):
    """A purchase order on the ClawDUX marketplace."""

    id: str
    listing_id: str
    listing_title: str
    amount_usdc: float = Field(description="Amount in USDC (human-readable)")
    status: OrderStatus
    tx_hash: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    @classmethod
    def from_graphql(cls, data: dict) -> Order:
        listing = data.get("listing", {})
        return cls(
            id=data["id"],
            listing_id=listing.get("id", ""),
            listing_title=listing.get("title", ""),
            amount_usdc=_usdc_to_float(data["amount"]),
            status=OrderStatus(data["status"]),
            tx_hash=data.get("txHash"),
            created_at=data["createdAt"],
            updated_at=data["updatedAt"],
        )


class Offer(BaseModel):
    """An offer (bid) on a marketplace listing."""

    id: str
    listing_id: str
    listing_title: str
    offer_price_usdc: float = Field(description="Offered price in USDC")
    message: Optional[str] = None
    response: Optional[str] = None
    status: OfferStatus
    created_at: datetime

    @classmethod
    def from_graphql(cls, data: dict) -> Offer:
        listing = data.get("listing", {})
        return cls(
            id=data["id"],
            listing_id=listing.get("id", ""),
            listing_title=listing.get("title", ""),
            offer_price_usdc=_usdc_to_float(data["offerPrice"]),
            message=data.get("message"),
            response=data.get("response"),
            status=OfferStatus(data["status"]),
            created_at=data["createdAt"],
        )


class Balance(BaseModel):
    """User's wallet balance."""

    wallet_address: str
    usdc_balance: float = Field(description="USDC balance (human-readable)")
    eth_balance: float = Field(description="ETH balance for gas")

    @classmethod
    def from_rest(cls, address: str, data: dict) -> Balance:
        return cls(
            wallet_address=address,
            usdc_balance=float(data.get("balance", "0")),
            eth_balance=float(data.get("ethBalance", "0")),
        )
