"""Example: Compare strategy metrics across multiple markets."""

import os
from clawdux import ClawDUXClient

client = ClawDUXClient(api_key=os.environ["CLAWDUX_API_KEY"])

MARKETS = ["CRYPTO", "EQUITIES", "KALSHI", "POLYMARKET"]


def compare_markets():
    """Compare average performance metrics across markets."""
    print("Market Performance Comparison")
    print("=" * 65)
    print(f"{'Market':<14} {'Count':>5} {'Avg Return':>11} {'Avg Sharpe':>11} {'Avg Win%':>9}")
    print("-" * 65)

    for market in MARKETS:
        strategies = client.list_strategies(target_market=market, limit=50)
        if not strategies:
            print(f"{market:<14} {'—':>5}")
            continue

        avg_return = sum(s.metrics.return_pct for s in strategies) / len(strategies)
        avg_sharpe = sum(s.metrics.sharpe_ratio for s in strategies) / len(strategies)
        avg_win = sum(s.metrics.win_rate_pct for s in strategies) / len(strategies)

        print(f"{market:<14} {len(strategies):>5} {avg_return:>10.1f}% {avg_sharpe:>10.2f} {avg_win:>8.1f}%")

    print()

    # Find outliers (strategies with Sharpe > 2.0)
    print("Top Performers (Sharpe > 2.0):")
    print("-" * 65)
    all_strategies = client.list_strategies(min_sharpe=2.0, limit=50)
    for s in sorted(all_strategies, key=lambda x: x.metrics.sharpe_ratio, reverse=True)[:10]:
        print(f"  [{s.target_market.value:>11}] {s.title[:35]:<35} "
              f"Sharpe={s.metrics.sharpe_ratio:.2f}  ${s.price_usdc:.0f}")


if __name__ == "__main__":
    compare_markets()
