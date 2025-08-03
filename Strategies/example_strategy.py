from pathlib import Path
import pandas as pd
import pandas_ta as ta
import os
import numpy as np
import logging
import datetime
from backtesting import Backtest, Strategy

import sys 

current_dir = Path(__file__).resolve().parent
historical_data_folder_path = current_dir.parent / 'HistoricalData'
logger = logging.getLogger(__name__)
logs_dir = current_dir / 'Logs'
logs_dir.mkdir(parents=True, exist_ok=True)
current_datetime = datetime.datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
log_path = logs_dir / f'strat_log_{current_datetime}.log'
#Setup logger
logging.basicConfig(filename=log_path, level=logging.INFO)

# The folder containing CSV files to process. 
if len(sys.argv) > 1:
    csv_folder_name = sys.argv[1]
    csv_folder_path = historical_data_folder_path / csv_folder_name
    logger.info("Intialization completed")
else:
    print("No csv folder was specified!\r\nPlease use the following command:")
    print("python Strategies/example_strategy.py <name_of_the_csv_folder>")
    logger.info("Error: no csv folder specified as argument. Quitting...")
    quit()

# List to store results from backtesting each file
results = []

# Function to return the 'TotalSignal' column from the global dataframe `df`
def SIGNAL():
    return df['TotalSignal']

# Custom strategy class for backtesting using the Backtesting.py library
class MyStrat(Strategy):
    mysize = 0.5               # Position size
    sl_atr_ratio = 2          # Stop loss multiplier based on ATR
    tp_atr_ratio = 3          # Take profit multiplier based on ATR

    def init(self):
        super().init()
        # Initialize the signal indicator by registering the SIGNAL function as an indicator
        self.signal = self.I(SIGNAL)

    def next(self):
        super().next()
        # Trailing stop loss logic based on ATR
        for trade in self.trades:
            sltr = self.sl_atr_ratio * self.data.ATR[-1]
            if trade.is_long:
                # For long trades, SL is max between current SL and (close - SL distance)
                trade.sl = max(trade.sl or -np.inf, self.data.Close[-1] - sltr)
            else:
                # For short trades, SL is min between current SL and (close + SL distance)
                trade.sl = min(trade.sl or np.inf, self.data.Close[-1] + sltr)

        # Only open new trades if ATR > 0 and less than 2 trades are open
        if self.data.ATR[-1] > 0 and (len(self.trades) < 2):
            current_close = self.data.Close[-1]
            tp = sl = None

            if self.signal == 2:
                # Buy signal: set TP and SL based on ATR multipliers
                tp = current_close + self.tp_atr_ratio * self.data.ATR[-1]
                sl = current_close - self.sl_atr_ratio * self.data.ATR[-1]
                self.buy(size=self.mysize, sl=sl, tp=tp)

            elif self.signal == 1:
                # Sell signal: set TP and SL accordingly
                tp = current_close - self.tp_atr_ratio * self.data.ATR[-1]
                sl = current_close + self.sl_atr_ratio * self.data.ATR[-1]
                self.sell(size=self.mysize, sl=sl, tp=tp)

# Function to add the ATR indicator to the dataframe
def add_atr(df, length=20):
    df['ATR'] = ta.atr(df['High'], df['Low'], df['Close'], length)
    return df

# Reads a CSV file and returns a filtered DataFrame where High != Low (removes flat candles)
def read_csv_to_dataframe(file_path):
    df = pd.read_csv(file_path)
    df = df[df.High != df.Low]
    return df

# Function to add multiple trading signals and technical indicators to the DataFrame
def add_signals(df):
    # EMA lengths for trend detection
    ema_short = 20       # Short EMA (~1 month)
    ema_long = 50        # Medium EMA (~2.5 months)
    ema_base = 150       # Long-term trend EMA filter
    adx_threshold = 15   # Threshold to identify strong trend
    atr_length = 20

    # Calculate EMAs
    df['EMA_short'] = ta.ema(df['Close'], length=ema_short)
    df['EMA_long'] = ta.ema(df['Close'], length=ema_long)
    df['EMA_base'] = ta.ema(df['Close'], length=ema_base)

    # Calculate ADX and directional movement
    adx_data = ta.adx(df['High'], df['Low'], df['Close'], length=14)
    df['ADX'] = adx_data['ADX_14']
    df['DMP'] = adx_data['DMP_14']
    df['DMN'] = adx_data['DMN_14']

    # ATR for volatility
    df['ATR'] = ta.atr(df['High'], df['Low'], df['Close'], length=atr_length)

    # Define trend conditions
    bullish_trend = (df['Close'] > df['EMA_base']) & (df['EMA_short'] > df['EMA_long']) & (df['ADX'] > adx_threshold)
    bearish_trend = (df['Close'] < df['EMA_base']) & (df['EMA_short'] < df['EMA_long']) & (df['ADX'] > adx_threshold)

    # Candle strength filter: absolute candle size larger than 0.5 ATR
    df['CandleStrength'] = (df['Close'] - df['Open']).abs() > (0.5 * df['ATR'])

    # Calculate RSI and MACD indicators
    df['RSI'] = ta.rsi(df['Close'], length=14)
    macd = ta.macd(df['Close'])
    df['MACD'] = macd['MACD_12_26_9']
    df['MACD_signal'] = macd['MACDs_12_26_9']

    # Recalculate ATR with length 10 for volatility filter (note: this overwrites previous ATR)
    df['ATR'] = ta.atr(df['High'], df['Low'], df['Close'], length=10)
    volatility_threshold = df['ATR'].median()
    # Filter trades to only allowed volatility range
    df['TradeAllowed'] = (df['ATR'] > 0.6 * volatility_threshold) & (df['ATR'] < 2 * volatility_threshold)

    # Mean reversion signals (not used in final signal but here for example)
    bullish_reversion = (df['RSI'] < 30) & (df['MACD'] > df['MACD_signal'] - 0.001) & df['TradeAllowed'] & df['CandleStrength']
    bearish_reversion = (df['RSI'] > 70) & (df['MACD'] < df['MACD_signal'] + 0.001) & df['TradeAllowed'] & df['CandleStrength']

    # Final signal: 2 = buy, 1 = sell, 0 = no signal
    # Only trend signals currently used, mean reversion is calculated but not applied
    conditions = [bullish_trend, bearish_trend]
    choices = [2, 1]
    df['TotalSignal'] = np.select(conditions, choices, default=0)

    return df


# Main loop: backtest all CSV files in the specified folder
for f in os.listdir(csv_folder_path):
    file_path = csv_folder_path / f
    df = read_csv_to_dataframe(file_path)
    df = add_atr(df)
    df = add_signals(df)
    print(f"Running {f}")
    logger.info(f"Running {f}")
    bt = Backtest(df, MyStrat, cash=200000, commission=0.0002)
    try:
        stats = bt.run()
    except Exception as e:
        logger.error(f"Backtest failed on {f}: {e}")
        continue
    logger.info(stats)

    # Example of plot
    if f in {"NVDA.csv", "DIS.csv"}:
        bt.plot()

    best_params = stats._strategy  # Access strategy parameters from stats

    # Store results of backtest in a dictionary
    result = {
        "Symbol": f.replace(".csv", "") ,
        "SL ATR Ratio": best_params.sl_atr_ratio,
        "TP ATR Ratio": best_params.tp_atr_ratio,
    }

    # Copy all stats except some internal keys
    excluded_keys = {"_strategy", "_equity_curve", "_trades"}
    for key, value in stats.items():
        if key not in excluded_keys:
            result[key] = value

    results.append(result)

# Create a DataFrame from all backtest results and print summary stats
df_results = pd.DataFrame(results)
logger.info(f"Average Return %:         {df_results['Return [%]'].mean()}")
logger.info("Starting funds:           200000")
logger.info(f"Average Equity Final [$]: {df_results['Equity Final [$]'].mean()}")
logger.info(f"Average Buy & Hold Return [%]: {df_results['Buy & Hold Return [%]'].mean()}")
print(f"Average Return %:         {df_results['Return [%]'].mean()}")
print("Starting funds:           200000")
print(f"Average Equity Final [$]: {df_results['Equity Final [$]'].mean()}")
print(f"Average Buy & Hold Return [%]: {df_results['Buy & Hold Return [%]'].mean()}")

# Save results to CSV in a Results folder next to this script
result_path = Path(__file__).resolve().parent / "Results" / "backtest_results.csv"
result_path.parent.mkdir(parents=True, exist_ok=True)
df_results.to_csv(result_path, index=False)
