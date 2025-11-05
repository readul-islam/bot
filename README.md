# Quotex Trading Bot - 3 Candle Analyzer

A Python-based trading bot for the Quotex platform that analyzes the last 3 candlesticks before market signals. This bot helps traders identify patterns and make informed decisions by displaying real-time candle analysis.

## Features

- 🔄 **Real-time Candle Monitoring**: Connects to Quotex via WebSocket to receive live candlestick data
- 📊 **3-Candle Pattern Analysis**: Analyzes the last 3 candles to identify trading patterns
- 🎯 **Pattern Recognition**: Detects common candlestick patterns including:
  - Bullish/Bearish Engulfing
  - Three White Soldiers / Three Black Crows
  - Morning Star / Evening Star
  - Hammer / Shooting Star
  - Ascending/Descending Triangles
- 📈 **Technical Indicators**: Calculates trend, momentum, and volatility
- 🎨 **Beautiful Console Display**: Color-coded output with formatted tables
- ⚙️ **Configurable**: Easy configuration via environment variables

## Prerequisites

- Python 3.8 or higher
- Quotex account (demo or real)
- pip or pnpm package manager

## Installation

1. **Clone or download this repository**

2. **Create and activate virtual environment** (recommended):

```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**:

```bash
# Install base dependencies first
pip install pandas numpy python-dotenv colorama tabulate beautifulsoup4 requests websocket-client pyfiglet

# Then install pyquotex from GitHub
pip install git+https://github.com/cleitonleonel/pyquotex.git
```

Or use the setup script:

```bash
./setup.sh
```

4. **Create a `.env` file** in the project root:

```bash
cp config_template.txt .env
```

5. **Edit `.env` file** with your Quotex credentials:

```
QUOTEX_EMAIL=your_email@example.com
QUOTEX_PASSWORD=your_password
ASSET=eurusd
TIMEFRAME=60
DEMO_MODE=true
```

### Configuration Options

- `QUOTEX_EMAIL`: Your Quotex account email
- `QUOTEX_PASSWORD`: Your Quotex account password
- `ASSET`: Trading pair (default: `eurusd`)
  - Examples: `eurusd`, `gbpusd`, `btcusd`, `ethusd`, etc.
- `TIMEFRAME`: Candle timeframe in seconds (default: `60`)
  - Common values: `60` (1 minute), `300` (5 minutes), `900` (15 minutes)
- `DEMO_MODE`: Set to `true` for demo account, `false` for real account

## Usage

Run the bot:

**Using virtual environment:**

```bash
source venv/bin/activate  # Activate venv first (if not already activated)
python3 quotex_bot.py
```

**Or use the run script:**

```bash
./run.sh
```

The bot will:

1. Connect to your Quotex account
2. Fetch the last 3 candles
3. Display them in a formatted table
4. Analyze patterns and generate signals
5. Continue monitoring for new candles every 5 seconds

Press `Ctrl+C` to stop the bot.

## Output Example

```
====================================================================================================
LAST 3 CANDLES ANALYSIS
====================================================================================================

+----------+---------------------+---------+---------+---------+---------+--------+---------+---------+
| #        | Timestamp           | Open    | High    | Low     | Close   | Type   | Body    | Range   |
+==========+=====================+=========+=========+=========+=========+========+=========+=========+
| Candle 1 | 2024-01-15 10:00:00 | 1.08500 | 1.08650 | 1.08450 | 1.08550 | Bullish| 0.00050 | 0.00200 |
| Candle 2 | 2024-01-15 10:01:00 | 1.08550 | 1.08600 | 1.08400 | 1.08450 | Bearish| 0.00100 | 0.00200 |
| Candle 3 | 2024-01-15 10:02:00 | 1.08450 | 1.08700 | 1.08400 | 1.08650 | Bullish| 0.00200 | 0.00300 |
+----------+---------------------+---------+---------+---------+---------+--------+---------+---------+

====================================================================================================
ANALYSIS RESULTS
====================================================================================================

Pattern: Bullish Engulfing
Signal: BULLISH
Strength: Strong
Description: Strong reversal pattern - last candle engulfs previous bearish candle

Trend: Uptrend
Momentum: Positive Momentum
Volatility: High - Increasing

Indicators:
  Price Change: 0.14%
  Avg Body Size: 0.00117
  Trend Strength: 15.23

====================================================================================================
```

## Pattern Recognition

The bot identifies the following patterns:

### Bullish Patterns

- **Bullish Engulfing**: Strong reversal signal when a bullish candle engulfs a bearish one
- **Three White Soldiers**: Three consecutive bullish candles with increasing closes
- **Morning Star**: Bearish → Doji → Bullish pattern indicating reversal
- **Hammer**: Long lower wick indicating potential bullish reversal
- **Ascending Triangle**: Higher lows indicating buying pressure

### Bearish Patterns

- **Bearish Engulfing**: Strong reversal signal when a bearish candle engulfs a bullish one
- **Three Black Crows**: Three consecutive bearish candles with decreasing closes
- **Evening Star**: Bullish → Doji → Bearish pattern indicating reversal
- **Shooting Star**: Long upper wick indicating potential bearish reversal
- **Descending Triangle**: Lower highs indicating selling pressure

## Important Notes

⚠️ **Disclaimer**:

- This bot uses **unofficial APIs** that are not officially supported by Quotex
- Using unofficial APIs may violate Quotex's Terms of Service
- Always test in demo mode first
- Trading involves financial risk - use at your own discretion

⚠️ **Security**:

- Never share your `.env` file or credentials
- The `.env` file is already in `.gitignore` to prevent accidental commits

## Troubleshooting

### Connection Issues

- Verify your credentials in the `.env` file
- Check your internet connection
- Ensure Quotex website is accessible

### Import Errors

- Make sure all dependencies are installed: `pip install -r requirements.txt`
- Verify Python version is 3.8+

### API Errors

- The `pyquotex` library may have changed - check the latest documentation
- Quotex may have updated their platform, requiring library updates

## Dependencies

- `pyquotex`: Unofficial Quotex API client
- `pandas`: Data manipulation
- `numpy`: Numerical calculations
- `python-dotenv`: Environment variable management
- `colorama`: Colored terminal output
- `tabulate`: Formatted table display

## Contributing

Feel free to submit issues or pull requests to improve this bot.

## License

This project is for educational purposes. Use at your own risk.

## Support

For issues related to:

- **Quotex Platform**: Contact Quotex support
- **pyquotex Library**: Check the [official documentation](https://cleitonleonel.github.io/pyquotex/en/)
- **This Bot**: Open an issue on this repository
