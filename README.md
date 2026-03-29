# Binance Futures Testnet Trading Bot (Python)

A small Python CLI application that places Market and Limit orders on Binance Futures Testnet (USDT-M) with a reusable structure, logging, and error handling.

## Features

- Places `MARKET` and `LIMIT` orders
- Supports both order sides: `BUY` and `SELL`
- CLI input validation for symbol, side, type, quantity, and price rules
- Structured architecture:
  - API client layer
  - Order service layer
  - Validation layer
  - CLI layer
- Logs request payloads, responses, and errors to a log file
- Handles validation errors, API errors, and network failures

## Project Structure

trading_bot/
bot/
**init**.py
client.py
orders.py
validators.py
logging_config.py
cli.py
logs/
market_order.log
limit_order.log
requirements.txt
.env.example
README.md

## Prerequisites

- Python 3.9+ (works on Python 3.x)
- Binance Futures Testnet account and API credentials
- Testnet base URL used by the app:
  - https://testnet.binancefuture.com

## Setup

1. Clone or unzip this project.
2. Create and activate a virtual environment.
3. Install dependencies:

   pip install -r requirements.txt

4. Set environment variables:

   Windows PowerShell:
   $env:BINANCE_API_KEY="your_key"
   $env:BINANCE_API_SECRET="your_secret"

   Linux/macOS:
   export BINANCE_API_KEY="your_key"
   export BINANCE_API_SECRET="your_secret"

## Run Examples

## Frontend (Web UI)

You can run a lightweight frontend in the browser:

streamlit run frontend.py

Then open the local URL shown in terminal (usually http://localhost:8501).

Frontend supports:

- MARKET and LIMIT orders
- BUY and SELL
- Mock mode (no API keys)
- Real mode with API keys (BINANCE_API_KEY and BINANCE_API_SECRET)

By default, mock mode is enabled in UI so you can test immediately.

### Quick run without creating API keys (mock mode)

python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001 --mock

python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 80000 --mock

This mode simulates responses and writes logs, so you can test the full CLI flow immediately.

### Market BUY

python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001

### Market SELL

python cli.py --symbol BTCUSDT --side SELL --type MARKET --quantity 0.001

### Limit BUY

python cli.py --symbol BTCUSDT --side BUY --type LIMIT --quantity 0.001 --price 50000

### Limit SELL

python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 80000

### Custom log file

python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001 --log-file logs/my_run.log

## Output Format

The CLI prints:

- Order request summary
- Order response details:
  - orderId
  - status
  - executedQty
  - avgPrice (or fallback value)
- Success or failure message

## Assumptions

- API credentials are valid and scoped for Binance Futures Testnet.
- Quantity and price precision must satisfy Binance symbol rules.
- For `LIMIT` orders, `timeInForce` defaults to `GTC`.

## Notes on Validation

- `symbol`: uppercase alphanumeric (example: BTCUSDT)
- `side`: BUY or SELL
- `type`: MARKET or LIMIT
- `quantity`: positive number
- `price`: required and positive for LIMIT; not allowed for MARKET

## Logs

This repository includes sample logs as requested:

- `logs/market_order.log` (sample MARKET order run)
- `logs/limit_order.log` (sample LIMIT order run)

During execution, default log file is `logs/trading_bot.log` unless `--log-file` is provided.

## Deliverable Checklist

- Source code: included
- README with setup, run examples, assumptions: included
- requirements.txt: included
- Log files for one MARKET and one LIMIT order: included
