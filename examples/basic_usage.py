"""Basic usage of the ClawDUX Python SDK."""

import os
from clawdux import ClawDUXClient

# Initialize client with your API key
client = ClawDUXClient(
    api_key=os.environ["CLAWDUX_API_KEY"],
    # base_url="https://api.clawdux.com",  # default
)

# List all crypto strategies
strategies = client.list_strategies(target_market="CRYPTO", limit=5)
for s in strategies:
    print(f"[{s.strategy_type.value}] {s.title}")
    print(f"  Price: ${s.price_usdc:.2f} USDC")
    print(f"  Return: {s.metrics.return_pct}%  Sharpe: {s.metrics.sharpe_ratio}")
    print(f"  Available: {s.copies_available}/{s.max_copies}")
    print()

# Get a specific strategy
if strategies:
    detail = client.get_strategy(strategies[0].id)
    print(f"Description: {detail.description[:100]}...")

# Check your balance
balance = client.get_balance()
print(f"\nWallet: {balance.wallet_address}")
print(f"USDC: ${balance.usdc_balance:.2f}")
print(f"ETH: {balance.eth_balance:.6f}")

# View your orders
orders = client.get_orders()
for order in orders:
    print(f"\nOrder {order.id[:8]}... — {order.listing_title}")
    print(f"  Amount: ${order.amount_usdc:.2f}  Status: {order.status.value}")
