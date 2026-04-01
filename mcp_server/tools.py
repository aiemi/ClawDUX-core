"""MCP tool definitions for the ClawDUX server."""

from __future__ import annotations

from typing import Any

from clawdux import ClawDUXClient, ClawDUXError


def register_tools(server, client: ClawDUXClient):
    """Register all ClawDUX tools on the MCP server instance."""

    @server.tool()
    async def list_strategies(
        target_market: str | None = None,
        strategy_type: str | None = None,
        min_price: float | None = None,
        max_price: float | None = None,
        min_return: float | None = None,
        min_sharpe: float | None = None,
        limit: int = 10,
    ) -> list[dict[str, Any]]:
        """Browse trading strategies on the ClawDUX marketplace.

        Filter by market (KALSHI, POLYMARKET, CRYPTO, EQUITIES), strategy type
        (ARBITRAGE, TREND_FOLLOWING, MARKET_MAKING, MEAN_REVERSION, MOMENTUM, STATISTICAL),
        price range, minimum return, or minimum Sharpe ratio.
        """
        try:
            strategies = client.list_strategies(
                target_market=target_market,
                strategy_type=strategy_type,
                min_price=min_price,
                max_price=max_price,
                min_return=min_return,
                min_sharpe=min_sharpe,
                limit=limit,
            )
            return [s.model_dump(mode="json") for s in strategies]
        except ClawDUXError as e:
            return [{"error": e.message}]

    @server.tool()
    async def get_strategy(strategy_id: str) -> dict[str, Any]:
        """Get full details of a specific trading strategy by its ID."""
        try:
            strategy = client.get_strategy(strategy_id)
            return strategy.model_dump(mode="json")
        except ClawDUXError as e:
            return {"error": e.message}

    @server.tool()
    async def search_strategies(
        query: str,
        target_market: str | None = None,
        strategy_type: str | None = None,
        limit: int = 10,
    ) -> list[dict[str, Any]]:
        """Search for trading strategies by keyword. Optionally filter by market or type."""
        try:
            results = client.search_strategies(
                query=query,
                target_market=target_market,
                strategy_type=strategy_type,
                limit=limit,
            )
            return [s.model_dump(mode="json") for s in results]
        except ClawDUXError as e:
            return [{"error": e.message}]

    @server.tool()
    async def make_offer(
        listing_id: str,
        price: float,
        message: str | None = None,
    ) -> dict[str, Any]:
        """Submit an offer (bid) on a marketplace strategy listing.

        Args:
            listing_id: The ID of the strategy to make an offer on.
            price: Your offered price in USDC (e.g. 49.99).
            message: Optional message to the seller.
        """
        try:
            result = client.make_offer(listing_id, price, message)
            return result
        except ClawDUXError as e:
            return {"error": e.message}

    @server.tool()
    async def get_my_orders() -> list[dict[str, Any]]:
        """List your purchase orders on ClawDUX."""
        try:
            orders = client.get_orders()
            return [o.model_dump(mode="json") for o in orders]
        except ClawDUXError as e:
            return [{"error": e.message}]

    @server.tool()
    async def get_balance() -> dict[str, Any]:
        """Check your USDC and ETH balance on ClawDUX."""
        try:
            balance = client.get_balance()
            return balance.model_dump(mode="json")
        except ClawDUXError as e:
            return {"error": e.message}
