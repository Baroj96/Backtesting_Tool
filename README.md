# Backtesting Tool 📈

This project is a simple and modular tool to perform **backtesting of financial strategies** using historical data from Yahoo Finance.

It is divided into two main components:
- A **downloader** located in the `Download/` folder
- User-defined **strategies** located in the `Strategies/` folder (with an example strategy included)

## 🛠 Requirements

Make sure you have Python 3.8+ installed.

Install the required dependencies with:

```bash
pip install -r requirements.txt
```

---

## 📥 Downloading Historical Data

> ⚠️ **IMPORTANT:**  
> Keep the `yfinance` module up to date. Also, keep note that if too many or heavy download requests are made in a short time, Yahoo Finance might slow down or block access.

### Description

This script can be used to download historical data of any symbol from Yahoo Finance. The output is a `.csv` file for each symbol, and it is **already formatted** to be used in the backtesting module.  
Each `.csv` file includes the following columns: **Open, High, Low, Close, Volume**.  
The output is saved inside the `HistoricalData` folder.

### Configuration

Before running the scripts, make sure to define the symbols you want to download in the `settings.json` file.

Example:

```json
"symbols": [
    "AAPL", "MSFT", "GOOGL", "AMZN", "TSLA", "META", "NVDA", "UNH", "JNJ",
    "V", "PG", "XOM", "JPM", "HD", "MA", "LLY", "CVX", "PEP", "ABBV",
    "KO", "MRK", "AVGO", "BAC", "COST", "MCD", "WMT", "PFE", "TMO", "DIS",
    "ADBE", "CSCO", "NFLX", "CMCSA", "ACN", "TXN", "INTC", "LIN", "NKE", "QCOM",
    "EURUSD=X", "GBPUSD=X", "USDJPY=X", "AUDUSD=X", "USDCAD=X", 
    "USDCHF=X", "NZDUSD=X", "EURGBP=X", "EURJPY=X", "GBPJPY=X",
    "BTC-USD", "ETH-USD", "BNB-USD", "XRP-USD", "ADA-USD"
]
```

### Running the script

To start the download:

1. Run `download.bat` or `python download_from_yf.py`
2. You will be asked to input:
   - **Start date**
   - **End date**
   - **Interval**

#### Available intervals

| Interval | Description                              |
|----------|------------------------------------------|
| `1m`     | 1 minute *(last 7 days only)*            |
| `2m`     | 2 minutes *(last 60 days only)*          |
| `5m`     | 5 minutes *(last 60 days only)*          |
| `15m`    | 15 minutes *(last 60 days only)*         |
| `30m`    | 30 minutes *(last 60 days only)*         |
| `60m`    | 60 minutes *(last 730 days)*             |
| `90m`    | 90 minutes *(last 60 days only)*         |
| `1d`     | Daily                                    |
| `5d`     | 5-day grouped data                       |
| `1wk`    | Weekly                                   |
| `1mo`    | Monthly                                  |
| `3mo`    | Quarterly                                |

### Logs

Logs for each execution can be found in the `Logs/` folder.

---
---

## 🧠 Example Strategy

The Strategies/ folder contains an example file demonstrating how to build a complete strategy using technical indicators. The output of the backtest will be saved as a CSV file in the Results/ folder. Additionally, you can visualize the trades on a graph. I’ve included two sample plots as an example.

### 📈 Strategy Logic

The strategy is based on two possible trading conditions:

- **Trend-following**: a BUY or SELL signal is generated when the price is above/below a long EMA and short EMAs are aligned.
- **Volatility and strength**: signals are filtered using ATR, ADX, and candle strength.

The final signals are stored in the `TotalSignal` column of the DataFrame, where:
- `2` = Buy signal
- `1` = Sell signal
- `0` = No action

### ⚙️ How to adapt it

To create your own strategy:

1. Copy the file `example_strategy.py` into `Strategies/yourstrategy.py`
2. Modify the `add_signals(df)` function to apply your logic
3. Ensure that the resulting DataFrame has a `TotalSignal` column with values `0`, `1`, or `2`
4. Customize the `MyStrat(Strategy)` class if you want to change risk or trailing stop logic

---

### 🏁 Running

Run the strategy script with:

```bash
python Strategies/example_strategy.py <name_of_the_csv_folder>
```

where name_of_the_csv_folder is the name of the folder contained in `HistoricalData` folder that contains csv files.

### Logs

Logs for each execution can be found in the `Logs/` folder. In these logs you can also find some information on how the strategy performed on average on each symbol.  
For example:
```bash
INFO:__main__:Average Return %:         2.0605814389179717
INFO:__main__:Starting funds:           200000
INFO:__main__:Average Equity Final [$]: 204121.1628778359
INFO:__main__:Average Buy & Hold Return [%]: 36.43422300151573
```
