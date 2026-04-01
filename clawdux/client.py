"""ClawDUX API client — wraps GraphQL and REST endpoints."""

from __future__ import annotations

from typing import Optional

import requests

from .exceptions import AuthError, ClawDUXError, NotFoundError, RateLimitError, ServerError, ValidationError
from .models import Balance, Offer, Order, Strategy, TargetMarket, StrategyType


_DEFAULT_BASE_URL = "https://api.clawdux.com"


class ClawDUXClient:
    """Synchronous Python client for the ClawDUX trading strategy marketplace.

    Example::

        from clawdux import ClawDUXClient

        client = ClawDUXClient(api_key="clawdux_abc123")
        strategies = client.list_strategies(target_market="CRYPTO")
        for s in strategies:
            print(f"{s.title}  ${s.price_usdc}")
    """

    def __init__(
        self,
        api_key: str,
        base_url: str = _DEFAULT_BASE_URL,
        timeout: int = 30,
    ):
        if not api_key or not api_key.startswith("clawdux_"):
            raise AuthError("API key must start with 'clawdux_'")

        self._api_key = api_key
        self._base_url = base_url.rstrip("/")
        self._graphql_url = f"{self._base_url}/graphql"
        self._rest_url = f"{self._base_url}/api/auth"
        self._timeout = timeout
        self._session = requests.Session()
        self._session.headers.update({
            "Authorization": f"ApiKey {self._api_key}",
            "Content-Type": "application/json",
        })

    # ── GraphQL transport ──────────────────────────────────────────────

    def _gql(self, query: str, variables: dict | None = None) -> dict:
        """Execute a GraphQL query and return the data dict."""
        payload = {"query": query}
        if variables:
            payload["variables"] = variables

        resp = self._session.post(self._graphql_url, json=payload, timeout=self._timeout)
        self._check_http(resp)

        body = resp.json()
        if "errors" in body and body["errors"]:
            msg = body["errors"][0].get("message", "Unknown GraphQL error")
            code = body["errors"][0].get("extensions", {}).get("code", "")
            if code == "UNAUTHENTICATED":
                raise AuthError(msg)
            raise ClawDUXError(msg)
        return body.get("data", {})

    def _rest_get(self, path: str) -> dict:
        resp = self._session.get(f"{self._rest_url}{path}", timeout=self._timeout)
        self._check_http(resp)
        return resp.json()

    def _rest_post(self, path: str, body: dict) -> dict:
        resp = self._session.post(f"{self._rest_url}{path}", json=body, timeout=self._timeout)
        self._check_http(resp)
        return resp.json()

    @staticmethod
    def _check_http(resp: requests.Response) -> None:
        if resp.status_code == 401:
            raise AuthError("Invalid or expired API key")
        if resp.status_code == 404:
            raise NotFoundError()
        if resp.status_code == 429:
            raise RateLimitError()
        if resp.status_code == 400:
            try:
                msg = resp.json().get("error", resp.text)
            except Exception:
                msg = resp.text
            raise ValidationError(str(msg))
        if resp.status_code >= 500:
            raise ServerError()
        resp.raise_for_status()

    # ── Strategies (Listings) ──────────────────────────────────────────

    _LISTING_FIELDS = """
        id title description targetMarket strategyType
        price maxCopies copiesSold
        returnPct maxDrawdownPct sharpeRatio winRatePct
        isActive createdAt updatedAt
    """

    def list_strategies(
        self,
        target_market: str | None = None,
        strategy_type: str | None = None,
        min_price: float | None = None,
        max_price: float | None = None,
        min_return: float | None = None,
        min_sharpe: float | None = None,
        limit: int = 20,
        offset: int = 0,
    ) -> list[Strategy]:
        """List strategies on the marketplace with optional filters.

        Args:
            target_market: Filter by market (KALSHI, POLYMARKET, CRYPTO, EQUITIES, OTHER).
            strategy_type: Filter by type (ARBITRAGE, TREND_FOLLOWING, MARKET_MAKING, etc.).
            min_price: Minimum price in USDC.
            max_price: Maximum price in USDC.
            min_return: Minimum return percentage.
            min_sharpe: Minimum Sharpe ratio.
            limit: Number of results (default 20, max 50).
            offset: Pagination offset.
        """
        filt: dict = {}
        if target_market:
            filt["targetMarket"] = target_market
        if strategy_type:
            filt["strategyType"] = strategy_type
        if min_price is not None:
            filt["minPrice"] = str(int(min_price * 1_000_000))
        if max_price is not None:
            filt["maxPrice"] = str(int(max_price * 1_000_000))
        if min_return is not None:
            filt["minReturn"] = min_return
        if min_sharpe is not None:
            filt["minSharpe"] = min_sharpe

        query = f"""
        query ListStrategies($filter: ListingFilter, $limit: Int, $offset: Int) {{
            listings(filter: $filter, limit: $limit, offset: $offset) {{
                {self._LISTING_FIELDS}
            }}
        }}
        """
        data = self._gql(query, {"filter": filt or None, "limit": limit, "offset": offset})
        return [Strategy.from_graphql(item) for item in data.get("listings", [])]

    def get_strategy(self, strategy_id: str) -> Strategy:
        """Get a single strategy by its ID.

        Raises:
            NotFoundError: If the strategy does not exist.
        """
        query = f"""
        query GetStrategy($id: ID!) {{
            listing(id: $id) {{
                {self._LISTING_FIELDS}
            }}
        }}
        """
        data = self._gql(query, {"id": strategy_id})
        listing = data.get("listing")
        if not listing:
            raise NotFoundError(f"Strategy {strategy_id} not found")
        return Strategy.from_graphql(listing)

    def search_strategies(
        self,
        query: str,
        target_market: str | None = None,
        strategy_type: str | None = None,
        limit: int = 20,
    ) -> list[Strategy]:
        """Search strategies by keyword in title and description.

        Note: The GraphQL API filters by market/type; keyword matching
        is done client-side for flexibility.
        """
        all_results = self.list_strategies(
            target_market=target_market,
            strategy_type=strategy_type,
            limit=50,
        )
        q_lower = query.lower()
        matched = [
            s for s in all_results
            if q_lower in s.title.lower() or q_lower in s.description.lower()
        ]
        return matched[:limit]

    # ── Orders ─────────────────────────────────────────────────────────

    _ORDER_FIELDS = """
        id amount status txHash createdAt updatedAt
        listing { id title }
    """

    def get_orders(self) -> list[Order]:
        """Get the authenticated user's purchase orders."""
        query = f"""
        query MyOrders {{
            myOrders {{
                {self._ORDER_FIELDS}
            }}
        }}
        """
        data = self._gql(query)
        return [Order.from_graphql(item) for item in data.get("myOrders", [])]

    def get_order(self, order_id: str) -> Order:
        """Get a single order by ID.

        Raises:
            NotFoundError: If the order does not exist.
        """
        query = f"""
        query GetOrder($id: ID!) {{
            order(id: $id) {{
                {self._ORDER_FIELDS}
            }}
        }}
        """
        data = self._gql(query, {"id": order_id})
        order = data.get("order")
        if not order:
            raise NotFoundError(f"Order {order_id} not found")
        return Order.from_graphql(order)

    def create_order(self, listing_id: str) -> dict:
        """Purchase a strategy via the REST buy endpoint.

        This locks USDC in escrow and creates an order. Requires the user
        to have sufficient USDC balance.

        Returns:
            dict with order details from the API.
        """
        return self._rest_post("/me/buy", {"listingId": listing_id})

    # ── Offers ─────────────────────────────────────────────────────────

    _OFFER_FIELDS = """
        id offerPrice message response status createdAt
        listing { id title }
    """

    def get_offers(self) -> list[Offer]:
        """Get the authenticated user's offers (sent and received)."""
        query = f"""
        query MyOffers {{
            myOffers {{
                {self._OFFER_FIELDS}
            }}
        }}
        """
        data = self._gql(query)
        return [Offer.from_graphql(item) for item in data.get("myOffers", [])]

    def make_offer(
        self,
        listing_id: str,
        price: float,
        message: str | None = None,
    ) -> dict:
        """Make an offer on a listing via the REST endpoint.

        Args:
            listing_id: The strategy listing ID.
            price: Offer price in USDC (human-readable, e.g. 49.99).
            message: Optional message to the seller.

        Returns:
            dict with offer details from the API.
        """
        body: dict = {
            "listingId": listing_id,
            "offerPrice": str(int(price * 1_000_000)),
        }
        if message:
            body["message"] = message
        return self._rest_post("/me/offer", body)

    # ── Balance ────────────────────────────────────────────────────────

    def get_balance(self) -> Balance:
        """Get the authenticated user's USDC and ETH balance."""
        me_data = self._gql("query { me { walletAddress } }")
        me = me_data.get("me")
        if not me:
            raise AuthError("Could not retrieve user profile")
        address = me["walletAddress"]

        balance_data = self._rest_get("/me/balance")
        return Balance.from_rest(address, balance_data)

    # ── User ───────────────────────────────────────────────────────────

    def get_me(self) -> dict:
        """Get the authenticated user's profile.

        Returns:
            dict with id, walletAddress, username, email.
        """
        data = self._gql("query { me { id walletAddress username email createdAt } }")
        return data.get("me", {})
