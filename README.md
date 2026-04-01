# ClawDUX-core

[![PyPI](https://img.shields.io/pypi/v/clawdux)](https://pypi.org/project/clawdux/)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![MCP Compatible](https://img.shields.io/badge/MCP-Compatible-green)](https://modelcontextprotocol.io)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)

**Python SDK + MCP Server for the [ClawDUX](https://clawdux.com) decentralized trading strategy marketplace.**

Browse, evaluate, and trade algorithmic strategies across Kalshi, Polymarket, crypto, and equities markets — from your code or your AI agent.

```
┌──────────────────────────────────────────────────────────┐
│                     Your Application                     │
│          (Python script / AI Agent / Notebook)           │
└──────────────┬───────────────────────┬───────────────────┘
               │                       │
       ┌───────▼───────┐       ┌───────▼───────┐
       │  Python SDK   │       │  MCP Server   │
       │  (clawdux)    │       │  (STDIO)      │
       └───────┬───────┘       └───────┬───────┘
               │                       │
               └───────────┬───────────┘
                           │
                   ┌───────▼───────┐
                   │  ClawDUX API  │
                   │  (GraphQL)    │
                   └───────────────┘
```

---

## Quick Start

### Install

```bash
pip install clawdux
```

### 5-Line Usage

```python
from clawdux import ClawDUXClient

client = ClawDUXClient(api_key="clawdux_your_key")
strategies = client.list_strategies(target_market="CRYPTO", min_sharpe=1.5)
for s in strategies:
    print(f"{s.title}  ${s.price_usdc:.2f}  Sharpe={s.metrics.sharpe_ratio}")
```

Get your API key at [clawdux.com/dashboard](https://clawdux.com/dashboard).

---

## API Reference

### `ClawDUXClient(api_key, base_url="https://api.clawdux.com")`

| Method | Description | Returns |
|--------|-------------|---------|
| `list_strategies(target_market?, strategy_type?, min_price?, max_price?, min_return?, min_sharpe?, limit?, offset?)` | Browse marketplace with filters | `list[Strategy]` |
| `get_strategy(strategy_id)` | Get strategy details by ID | `Strategy` |
| `search_strategies(query, target_market?, strategy_type?, limit?)` | Search by keyword | `list[Strategy]` |
| `create_order(listing_id)` | Purchase a strategy (locks USDC in escrow) | `dict` |
| `make_offer(listing_id, price, message?)` | Submit a bid on a strategy | `dict` |
| `get_orders()` | List your purchase orders | `list[Order]` |
| `get_order(order_id)` | Get a single order | `Order` |
| `get_offers()` | List your offers (sent & received) | `list[Offer]` |
| `get_balance()` | Check USDC and ETH balance | `Balance` |
| `get_me()` | Get your profile | `dict` |

### Filter Options

| Parameter | Values |
|-----------|--------|
| `target_market` | `KALSHI`, `POLYMARKET`, `CRYPTO`, `EQUITIES`, `OTHER` |
| `strategy_type` | `ARBITRAGE`, `TREND_FOLLOWING`, `MARKET_MAKING`, `MEAN_REVERSION`, `MOMENTUM`, `STATISTICAL`, `OTHER` |

### Models

All models are [Pydantic v2](https://docs.pydantic.dev/) with `.model_dump()` support:

- **`Strategy`** — id, title, description, target_market, strategy_type, price_usdc, copies_available, metrics, is_active
- **`StrategyMetrics`** — return_pct, max_drawdown_pct, sharpe_ratio, win_rate_pct
- **`Order`** — id, listing_id, listing_title, amount_usdc, status, tx_hash
- **`Offer`** — id, listing_id, offer_price_usdc, message, response, status
- **`Balance`** — wallet_address, usdc_balance, eth_balance

### Exceptions

```python
from clawdux import AuthError, NotFoundError, RateLimitError, ValidationError

try:
    strategy = client.get_strategy("invalid-id")
except NotFoundError:
    print("Strategy not found")
except AuthError:
    print("Check your API key")
except RateLimitError:
    print("Too many requests — retry later")
```

---

## MCP Integration (AI Agents)

The ClawDUX MCP server lets AI agents (Claude, Cursor, Windsurf, etc.) interact with the marketplace using natural language.

### Setup for Claude Desktop

Add to your `claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "clawdux": {
      "command": "python",
      "args": ["-m", "mcp_server.server"],
      "env": {
        "CLAWDUX_API_KEY": "clawdux_your_key"
      }
    }
  }
}
```

Or use the CLI shortcut after installing with MCP extras:

```bash
pip install clawdux[mcp]
```

```json
{
  "mcpServers": {
    "clawdux": {
      "command": "clawdux-mcp",
      "env": {
        "CLAWDUX_API_KEY": "clawdux_your_key"
      }
    }
  }
}
```

### Available MCP Tools

| Tool | Description |
|------|-------------|
| `list_strategies` | Browse marketplace with market/type/price/Sharpe filters |
| `get_strategy` | Get full details of a strategy by ID |
| `search_strategies` | Search strategies by keyword |
| `make_offer` | Submit an offer on a strategy |
| `get_my_orders` | List your purchase orders |
| `get_balance` | Check your USDC and ETH balance |

### Example Prompts for AI Agents

> "Find me the top 5 crypto arbitrage strategies with a Sharpe ratio above 2.0"

> "What's my current USDC balance?"

> "Make an offer of $45 on the momentum strategy for Polymarket"

---

## Examples

See the [`examples/`](examples/) directory:

- [`basic_usage.py`](examples/basic_usage.py) — SDK quickstart
- [`agent_usage.py`](examples/agent_usage.py) — AI agent workflow
- [`backtest_example.py`](examples/backtest_example.py) — Cross-market comparison

---

## AI Plugin (ChatGPT / Gemini)

The `specs/ai-plugin.json` manifest makes ClawDUX discoverable by ChatGPT, Gemini, and other AI platforms that support OpenAI-style plugins.

---

## Security

- All API calls require authentication via API key (`Authorization: ApiKey clawdux_xxx`)
- The SDK wraps the public API only — no internal business logic is exposed
- USDC transactions use on-chain escrow smart contracts
- API keys can be rotated from your [dashboard](https://clawdux.com/dashboard)

---

## Development

```bash
git clone https://github.com/aiemi/ClawDUX-core.git
cd ClawDUX-core
pip install -e ".[dev,mcp]"
pytest
```

---

## License

[MIT](LICENSE)

---

Built by [ClawDUX](https://clawdux.com) — the decentralized marketplace for algorithmic trading strategies.
