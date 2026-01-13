# Arbitrage Bot - Multi-Exchange Scanner with Telegram Alerts

## Overview

This advanced arbitrage scanner monitors **5 exchanges simultaneously** using async parallel fetching for maximum speed. It identifies profitable trading opportunities across Binance, Kraken, Bybit, KuCoin, and OKX.

## Features

✨ **Multi-Exchange Support**: Monitors 5 major exchanges in parallel
⚡ **Async Performance**: Uses `ccxt.async_support` for simultaneous API calls
🔍 **Comprehensive Analysis**: Compares all possible exchange pairs
📱 **Smart Alerts**: Telegram notifications for opportunities > 0.5%
🛡️ **Robust Error Handling**: Continues even if exchanges fail
💰 **Fee Calculation**: Accounts for 0.1% trading fees

## 1. Install Required Packages

```bash
pip install -r requirements.txt
```

Or install manually:
```bash
pip install ccxt python-telegram-bot
```

## 2. Create a Telegram Bot

1. Open Telegram and search for `@BotFather`
2. Start a chat and send `/newbot`
3. Follow the instructions to name your bot
4. Copy the **Bot Token** (looks like: `123456789:ABCdefGHIjklMNOpqrsTUVwxyz`)

## 3. Get Your Chat ID

1. Search for `@userinfobot` on Telegram
2. Start a chat and send any message
3. Copy your **Chat ID** (looks like: `123456789`)

Alternatively:
- Send a message to your bot
- Visit: `https://api.telegram.org/bot<YOUR_BOT_TOKEN>/getUpdates`
- Look for `"chat":{"id":YOUR_CHAT_ID}`

## 4. Configure the Bot

Open `arbitrage.py` and replace:

```python
TELEGRAM_BOT_TOKEN = 'YOUR_BOT_TOKEN_HERE'  # Replace with your bot token
TELEGRAM_CHAT_ID = 'YOUR_CHAT_ID_HERE'      # Replace with your chat ID
```

## 5. Run the Scanner

```bash
python arbitrage.py
```

## Monitored Exchanges

- **Binance** - World's largest exchange
- **Kraken** - Established US exchange
- **Bybit** - Popular derivatives platform
- **KuCoin** - Wide altcoin selection
- **OKX** - Major global exchange

## Monitored Pairs

- BTC/USDT
- ETH/USDT
- SOL/USDT
- XRP/USDT

## How It Works

1. **Initialization**: Connects to all 5 exchanges asynchronously
2. **Parallel Fetching**: Uses `asyncio.gather()` to fetch prices from all exchanges simultaneously
3. **Smart Analysis**: Compares all possible buy/sell exchange pairs
4. **Best Opportunity**: Identifies the most profitable arbitrage route
5. **Telegram Alert**: Sends notification if profit > 0.5%

## Alert Format

```
🚨 ARBITRAGE ALERT 🚨

💎 Pair: ETH/USDT
📉 Buy: Bybit @ $3178.37
📈 Sell: Kraken @ $3195.58

💰 Net Profit: 0.52%
```

## Performance Benefits

**Before (Sequential)**: 2 exchanges × 5 seconds each = 10+ seconds per symbol
**After (Parallel)**: 5 exchanges × ~1 second = Ultra-fast scanning

The async implementation reduces scan time by up to **80%**, allowing you to catch arbitrage opportunities before they disappear.

## Stopping the Scanner

Press `Ctrl+C` to safely stop the scanner. The script will:
- Close all exchange connections gracefully
- Display cleanup status
- Exit cleanly

## Troubleshooting

- **Bot not sending messages**: Make sure you've started a conversation with your bot by searching for it on Telegram and clicking "Start"
- **Invalid token/chat ID**: Double-check the values in arbitrage.py
- **Exchange timeouts**: The scanner automatically skips failed exchanges and continues with others
- **Rate limiting**: Built-in rate limiting prevents API bans

## Advanced Configuration

### Adjust Profit Threshold

In `find_best_arbitrage_opportunities()`, change:
```python
if best_profit_percent > 0.5:  # Change 0.5 to your desired threshold
```

### Add More Symbols

In `main()` function:
```python
symbols = ['BTC/USDT', 'ETH/USDT', 'SOL/USDT', 'XRP/USDT', 'MATIC/USDT']
```

### Modify Scan Interval

In `main()` function:
```python
await asyncio.sleep(10)  # Change 10 to desired seconds
```
