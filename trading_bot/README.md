# Binance Futures Testnet Trading Bot

A clean, structured Python CLI application for placing orders on the **Binance USDT-M Futures Testnet**.

---

## Project Structure

```
trading_bot/
├── bot/
│   ├── __init__.py
│   ├── client.py          # Binance REST client (auth, signing, HTTP)
│   ├── orders.py          # Order placement logic + pretty printing
│   ├── validators.py      # CLI input validation
│   └── logging_config.py  # Rotating file + console logging setup
├── logs/
│   ├── market_order.log   # Sample MARKET order log
│   ├── limit_order.log    # Sample LIMIT order log
│   └── trading_bot.log    # Live log (auto-created on first run)
├── cli.py                 # CLI entry point (argparse)
├── requirements.txt
└── README.md
```

---

## Setup

### 1. Clone / unzip the project

```bash
git clone <repo-url>
cd trading_bot
```

### 2. Create a virtual environment (recommended)

```bash
python -m venv venv
source venv/bin/activate        # Linux / macOS
venv\Scripts\activate.bat       # Windows
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Register on Binance Futures Testnet

1. Visit [https://testnet.binancefuture.com](https://testnet.binancefuture.com)
2. Log in with your GitHub account.
3. Go to **API Management** → create a new key pair.
4. Copy the **API Key** and **Secret Key**.

### 5. Set environment variables

```bash
# Linux / macOS
export BINANCE_API_KEY=your_api_key_here
export BINANCE_API_SECRET=your_api_secret_here

# Windows (PowerShell)
$env:BINANCE_API_KEY = "your_api_key_here"
$env:BINANCE_API_SECRET = "your_api_secret_here"
```

---

## How to Run

### General usage

```
python cli.py [--log-level LEVEL] <command> [options]
```

`--log-level` choices: `DEBUG | INFO | WARNING | ERROR` (default: `INFO`)

---

### Place a MARKET order

```bash
# Market BUY — 0.001 BTC
python cli.py place-order --symbol BTCUSDT --side BUY --type MARKET --qty 0.001

# Market SELL — 0.5 ETH
python cli.py place-order --symbol ETHUSDT --side SELL --type MARKET --qty 0.5
```

**Sample output:**
```
────────────────────────────────────────────────────────────
  ORDER REQUEST SUMMARY
────────────────────────────────────────────────────────────
  Symbol     : BTCUSDT
  Side       : BUY
  Type       : MARKET
  Quantity   : 0.001
────────────────────────────────────────────────────────────

────────────────────────────────────────────────────────────
  ORDER RESPONSE
────────────────────────────────────────────────────────────
  Order ID   : 4208413892
  Symbol     : BTCUSDT
  Side       : BUY
  Type       : MARKET
  Status     : FILLED
  Quantity   : 0.001
  Executed   : 0.001
  Avg Price  : 67312.50 USDT
────────────────────────────────────────────────────────────

  Order placed successfully! (orderId: 4208413892)
```

---

### Place a LIMIT order

```bash
# Limit SELL — 0.001 BTC at 72,000 USDT
python cli.py place-order --symbol BTCUSDT --side SELL --type LIMIT --qty 0.001 --price 72000

# Limit BUY — 1 ETH at 3,500 USDT
python cli.py place-order --symbol ETHUSDT --side BUY --type LIMIT --qty 1 --price 3500
```

---

### Bonus: Place a STOP_MARKET order

```bash
# Stop-Market BUY — triggers when price hits 95,000
python cli.py place-order --symbol BTCUSDT --side BUY --type STOP_MARKET --qty 0.001 --stop-price 95000
```

---

### List open orders

```bash
# All open orders
python cli.py open-orders

# Filtered by symbol
python cli.py open-orders --symbol BTCUSDT
```

---

### Cancel an order

```bash
python cli.py cancel-order --symbol BTCUSDT --order-id 4208419307
```

---

### Enable verbose debug logging

```bash
python cli.py --log-level DEBUG place-order --symbol BTCUSDT --side BUY --type MARKET --qty 0.001
```

---

## Logging

All API requests, responses, and errors are logged to `logs/trading_bot.log`.

- **File handler**: captures `INFO` and above (rotating, max 5 MB × 3 backups).
- **Console handler**: shows `WARNING` and above only — keeps CLI output clean.
- Sample logs for a MARKET and LIMIT order are included in `logs/`.

Log format:
```
2025-06-01 10:12:03 | INFO     | trading_bot.client | Order placed — orderId=... status=FILLED ...
```

---

## Error Handling

| Scenario | Behaviour |
|---|---|
| Missing API credentials | Prints setup instructions and exits |
| Invalid symbol / side / type | Validation error with clear message |
| LIMIT order missing price | Validation error |
| MARKET order with price | Validation error |
| Binance API error (e.g. -1121) | Prints API code + message and exits |
| Network timeout / connection failure | Prints network error and exits |

---

## Dependencies

| Package | Purpose |
|---|---|
| `requests` | HTTP calls to Binance REST API |

No `python-binance` required — all API interaction is via direct REST calls using HMAC-SHA256 signing.

---

## Assumptions

- Targets **USDT-M Futures Testnet** only (`https://testnet.binancefuture.com`).
- `timeInForce` defaults to `GTC` (Good Till Cancelled) for LIMIT orders.
- Quantity precision must match Binance's symbol filters (e.g. 0.001 BTC minimum for BTCUSDT on testnet).
- API credentials are loaded from environment variables (not hardcoded).
- Python 3.10+ required (uses `tuple[str, str]` type hint syntax).

---

## Author

Built for Primetrade.ai Python Developer Intern Assignment.
