import ccxt.async_support as ccxt
import asyncio
import os
from datetime import datetime
from telegram import Bot
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Telegram Bot Configuration
TELEGRAM_BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')
TELEGRAM_CHAT_ID = os.getenv('TELEGRAM_CHAT_ID')

# Validate required environment variables
def validate_env_variables():
    """Validate that all required environment variables are set."""
    required_vars = {
        'TELEGRAM_BOT_TOKEN': TELEGRAM_BOT_TOKEN,
        'TELEGRAM_CHAT_ID': TELEGRAM_CHAT_ID
    }
    
    missing_vars = []
    for var_name, var_value in required_vars.items():
        if not var_value or var_value == 'YOUR_BOT_TOKEN_HERE' or var_value == 'YOUR_CHAT_ID_HERE':
            missing_vars.append(var_name)
    
    if missing_vars:
        raise ValueError(
            f"Missing required environment variables: {', '.join(missing_vars)}\n"
            f"Please set them in your .env file or as environment variables.\n"
            f"See .env.example for reference."
        )

# Validate environment variables before proceeding
validate_env_variables()

# List of exchanges to monitor
EXCHANGE_NAMES = ['binance', 'kraken', 'bybit', 'kucoin', 'okx']

# Initialize Telegram bot
bot = Bot(token=TELEGRAM_BOT_TOKEN)

# Global variable to store exchange instances
exchanges = {}


async def initialize_exchanges():
    """
    Initialize all exchange objects asynchronously.
    
    Returns:
        dict: Dictionary of exchange name to exchange instance
    """
    global exchanges
    exchanges = {}
    
    for exchange_name in EXCHANGE_NAMES:
        try:
            exchange_class = getattr(ccxt, exchange_name)
            exchanges[exchange_name] = exchange_class({
                'enableRateLimit': True,  # Respect rate limits
                'timeout': 10000,  # 10 second timeout
            })
            print(f"✓ Initialized {exchange_name}")
        except Exception as e:
            print(f"✗ Failed to initialize {exchange_name}: {e}")
    
    return exchanges


async def fetch_ticker_from_exchange(exchange_name, exchange, symbol):
    """
    Fetch ticker from a single exchange.
    
    Args:
        exchange_name (str): Name of the exchange
        exchange: Exchange instance
        symbol (str): Trading pair symbol
    
    Returns:
        dict: Exchange data with bid/ask prices or None on error
    """
    try:
        ticker = await exchange.fetch_ticker(symbol)
        
        # Extract bid and ask prices
        bid = ticker.get('bid')
        ask = ticker.get('ask')
        
        if bid is None or ask is None:
            return None
        
        return {
            'exchange': exchange_name,
            'bid': bid,
            'ask': ask
        }
    
    except Exception as e:
        print(f"  ⚠ {exchange_name}: {str(e)[:50]}...")
        return None


async def fetch_all_prices(symbol):
    """
    Fetch ticker prices from all exchanges simultaneously using asyncio.gather.
    
    Args:
        symbol (str): Trading pair (e.g., 'ETH/USDT')
    
    Returns:
        list: List of dicts with exchange data [{'exchange': name, 'bid': price, 'ask': price}, ...]
    """
    # Create fetch tasks for all exchanges
    tasks = [
        fetch_ticker_from_exchange(exchange_name, exchange, symbol)
        for exchange_name, exchange in exchanges.items()
    ]
    
    # Execute all fetches in parallel
    results = await asyncio.gather(*tasks, return_exceptions=True)
    
    # Filter out None results and exceptions
    valid_results = []
    for result in results:
        if result is not None and not isinstance(result, Exception):
            valid_results.append(result)
    
    return valid_results


async def send_telegram_alert(message):
    """
    Send a text message to the configured Telegram chat.
    
    Args:
        message (str): The message to send
    """
    try:
        await bot.send_message(chat_id=TELEGRAM_CHAT_ID, text=message, parse_mode='Markdown')
        print("📱 Telegram alert sent successfully!")
    except Exception as e:
        print(f"⚠ Failed to send Telegram alert: {e}")


def find_best_arbitrage(results):
    """
    Find the absolute best arbitrage opportunity by comparing lowest ask vs highest bid.
    
    Args:
        results (list): List of dicts with exchange data [{'exchange': name, 'bid': price, 'ask': price}, ...]
    
    Returns:
        dict: Best arbitrage opportunity or None if not profitable
    """
    if len(results) < 2:
        return None
    
    # Find the exchange with the Lowest Ask (best place to Buy)
    lowest_ask_exchange = min(results, key=lambda x: x['ask'])
    
    # Find the exchange with the Highest Bid (best place to Sell)
    highest_bid_exchange = max(results, key=lambda x: x['bid'])
    
    lowest_ask = lowest_ask_exchange['ask']
    highest_bid = highest_bid_exchange['bid']
    buy_exchange = lowest_ask_exchange['exchange']
    sell_exchange = highest_bid_exchange['exchange']
    
    # Calculate profit percentage (accounting for fees)
    fee_rate = 0.001  # 0.1% per trade
    buy_cost = lowest_ask * (1 + fee_rate)
    sell_revenue = highest_bid * (1 - fee_rate)
    profit = sell_revenue - buy_cost
    profit_percent = (profit / buy_cost) * 100
    
    # Check if there's a profitable opportunity AFTER fees
    if profit_percent > 0:
        # Print the result
        print(f"\n{'='*50}")
        print(f"✓ BEST ARBITRAGE FOUND!")
        print(f"{'='*50}")
        print(f"Buy on {buy_exchange.upper()} at ${lowest_ask:.2f} → Sell on {sell_exchange.upper()} at ${highest_bid:.2f}")
        print(f"Profit: ${profit:.2f} per unit ({profit_percent:.4f}%)")
        
        return {
            'buy_exchange': buy_exchange,
            'sell_exchange': sell_exchange,
            'buy_price': lowest_ask,
            'sell_price': highest_bid,
            'profit': profit,
            'profit_percent': profit_percent
        }
    else:
        print(f"\nNo profitable arbitrage after fees.")
        print(f"  Best spread: Buy on {buy_exchange.upper()} (${lowest_ask:.2f}) → Sell on {sell_exchange.upper()} (${highest_bid:.2f})")
        print(f"  Net result: ${profit:.2f} per unit ({profit_percent:.4f}%)")
        return None


async def main():
    """Main async function to run the arbitrage scanner."""
    # List of trading pairs to monitor
    symbols = ['BTC/USDT', 'ETH/USDT', 'SOL/USDT', 'XRP/USDT']
    
    print("=" * 60)
    print("MULTI-EXCHANGE ARBITRAGE SCANNER")
    print("=" * 60)
    
    # Initialize all exchanges
    print("\nInitializing exchanges...")
    await initialize_exchanges()
    
    if not exchanges:
        print("❌ No exchanges initialized. Exiting.")
        return
    
    print(f"\n✓ Monitoring {len(exchanges)} exchanges: {', '.join(exchanges.keys())}")
    print(f"✓ Tracking {len(symbols)} symbols: {', '.join(symbols)}")
    print("\n🔄 Scanning every 10 seconds. Press Ctrl+C to stop.\n")
    
    try:
        while True:
            # Get current timestamp
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            print(f"\n{'#'*60}")
            print(f"⏰ Scan Time: {timestamp}")
            print(f"{'#'*60}")
            
            # Iterate through each symbol
            for symbol in symbols:
                try:
                    print(f"\n{'='*50}")
                    print(f"📊 Analyzing: {symbol}")
                    print(f"{'='*50}")
                    
                    # Fetch prices from ALL exchanges simultaneously
                    price_data = await fetch_all_prices(symbol)
                    
                    if price_data:
                        print(f"✓ Retrieved data from {len(price_data)}/{len(exchanges)} exchanges")
                        
                        # Display all exchange prices
                        print(f"\nCurrent Prices for {symbol}:")
                        for data in price_data:
                            print(f"  {data['exchange'].capitalize():10} - Bid: ${data['bid']:.2f} | Ask: ${data['ask']:.2f}")
                        
                        # Find best arbitrage using simple min/max approach
                        best_arb = find_best_arbitrage(price_data)
                        
                        # Send Telegram alert if profitable and > 0.5%
                        if best_arb and best_arb['profit_percent'] > 0.5:
                            alert_message = (
                                f"🚨 *ARBITRAGE ALERT* 🚨\n\n"
                                f"💎 *Pair:* `{symbol}`\n"
                                f"📉 *Buy:* {best_arb['buy_exchange'].upper()} @ *${best_arb['buy_price']:.2f}*\n"
                                f"📈 *Sell:* {best_arb['sell_exchange'].upper()} @ *${best_arb['sell_price']:.2f}*\n\n"
                                f"💰 *Net Profit: {best_arb['profit_percent']:.2f}%*"
                            )
                            await send_telegram_alert(alert_message)
                    else:
                        print(f"❌ No valid price data retrieved for {symbol}")
                    
                except Exception as e:
                    print(f"⚠ Unexpected Error for {symbol}: {e}")
                    continue
            
            # Wait 10 seconds before next scan
            print(f"\n{'='*60}")
            print("⏳ Waiting 10 seconds before next scan...")
            print(f"{'='*60}")
            await asyncio.sleep(10)
            
    except KeyboardInterrupt:
        print("\n\n🛑 Scanner stopped by user. Cleaning up...")
    finally:
        # Close all exchange connections
        print("Closing exchange connections...")
        for exchange_name, exchange in exchanges.items():
            try:
                await exchange.close()
                print(f"  ✓ Closed {exchange_name}")
            except Exception as e:
                print(f"  ✗ Error closing {exchange_name}: {e}")
        
        print("\n✅ Thank you for using the Arbitrage Scanner!")


if __name__ == "__main__":
    # Run the async main function
    asyncio.run(main())
