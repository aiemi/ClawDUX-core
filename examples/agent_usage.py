"""Example: AI agent using the ClawDUX SDK to find and evaluate strategies."""

import os
from clawdux import ClawDUXClient

client = ClawDUXClient(api_key=os.environ["CLAWDUX_API_KEY"])


def find_best_strategy(market: str = "CRYPTO", min_sharpe: float = 1.5):
    """An AI agent workflow: find the best risk-adjusted strategy."""

    # Step 1: Search for high-Sharpe strategies
    strategies = client.list_strategies(
        target_market=market,
        min_sharpe=min_sharpe,
        limit=20,
    )

    if not strategies:
        print(f"No strategies found with Sharpe >= {min_sharpe}")
        return None

    # Step 2: Rank by Sharpe ratio (descending)
    ranked = sorted(strategies, key=lambda s: s.metrics.sharpe_ratio, reverse=True)

    print(f"Found {len(ranked)} strategies with Sharpe >= {min_sharpe}:\n")
    for i, s in enumerate(ranked[:5], 1):
        print(f"  {i}. {s.title}")
        print(f"     Sharpe: {s.metrics.sharpe_ratio:.2f}  "
              f"Return: {s.metrics.return_pct:.1f}%  "
              f"Drawdown: {s.metrics.max_drawdown_pct:.1f}%  "
              f"Price: ${s.price_usdc:.2f}")

    # Step 3: Check balance before making an offer
    balance = client.get_balance()
    best = ranked[0]

    if balance.usdc_balance >= best.price_usdc:
        print(f"\nBalance (${balance.usdc_balance:.2f}) sufficient for "
              f"'{best.title}' (${best.price_usdc:.2f})")
        print("Ready to make an offer or purchase.")
    else:
        print(f"\nInsufficient balance (${balance.usdc_balance:.2f}) "
              f"for '{best.title}' (${best.price_usdc:.2f})")
        print(f"Deposit {best.price_usdc - balance.usdc_balance:.2f} USDC to proceed.")

    return best


if __name__ == "__main__":
    find_best_strategy()
