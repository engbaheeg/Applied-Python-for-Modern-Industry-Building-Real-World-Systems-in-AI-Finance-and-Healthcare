
# =========================
# Section 4.2: Connecting to Live Market Data via Brokerage APIs
# =========================
import os
import requests
import pandas as pd
from datetime import datetime, timedelta

# In a real environment, load these from secure environment variables
API_KEY = os.getenv("BROKER_API_KEY")
API_SECRET = os.getenv("BROKER_API_SECRET")
BASE_URL = "https://paper-api.brokerage.com/v2"

def fetch_market_data(symbol: str, days: int) -> pd.DataFrame:
    """Fetches historical OHLCV data for a given ticker symbol."""
    endpoint = f"{BASE_URL}/stocks/{symbol}/bars"
    
    headers = {
        "APCA-API-KEY-ID": API_KEY,
        "APCA-API-SECRET-KEY": API_SECRET
    }
    
    start_date = (datetime.utcnow() - timedelta(days=days)).strftime('%Y-%m-%dT%H:%M:%SZ')
    params = {"timeframe": "1Day", "start": start_date}
    
    response = requests.get(endpoint, headers=headers, params=params)
    response.raise_for_status()  # Fail fast if the API rejects us
    
    # Parse JSON and convert to a structured DataFrame
    data = response.json().get('bars', [])
    df = pd.DataFrame(data)
    if not df.empty:
        df['t'] = pd.to_datetime(df['t'])
        df.set_index('t', inplace=True)
        
    return df

# Example usage
# aapl_data = fetch_market_data("AAPL", 100)
# print(aapl_data.tail())

# =========================
# Section 4.3: Developing Moving Average and Momentum Strategies
# =========================
def generate_sma_signals(df: pd.DataFrame, fast_window: int = 20, slow_window: int = 50) -> pd.DataFrame:
    """Generates buy/sell signals based on SMA crossover logic."""
    # Ensure we don't modify the original dataframe directly
    signals = df.copy()
    
    # Calculate moving averages using pandas rolling windows
    signals['Fast_SMA'] = signals['c'].rolling(window=fast_window).mean()
    signals['Slow_SMA'] = signals['c'].rolling(window=slow_window).mean()
    
    # Initialize signal column with zeros
    signals['Signal'] = 0.0
    
    # Generate signals: 1 for Buy (Fast > Slow), 0 for Sell (Fast <= Slow)
    # We slice [slow_window:] to avoid false signals during the warmup period
    signals.iloc[slow_window:, signals.columns.get_loc('Signal')] = \
        (signals['Fast_SMA'][slow_window:] > signals['Slow_SMA'][slow_window:]).astype(float)
    
    # Calculate the daily change in signal to identify exact crossover points
    signals['Position_Change'] = signals['Signal'].diff()
    
    return signals

# =========================
# Section 4.4: Backtesting Your Algorithm Against Historical Data
# =========================
def backtest_strategy(signals_df: pd.DataFrame, initial_capital: float = 10000.0) -> pd.DataFrame:
    """Simulates trading performance based on generated signals."""
    # Calculate the daily percentage return of the underlying asset
    signals_df['Asset_Returns'] = signals_df['c'].pct_change()
    
    # Shift the signal by 1 day to simulate buying at the NEXT day's open
    # This prevents Look-Ahead Bias
    signals_df['Strategy_Returns'] = signals_df['Signal'].shift(1) * signals_df['Asset_Returns']
    
    # Calculate cumulative returns
    signals_df['Cumulative_Asset'] = (1 + signals_df['Asset_Returns']).cumprod() * initial_capital
    signals_df['Cumulative_Strategy'] = (1 + signals_df['Strategy_Returns']).cumprod() * initial_capital
    
    return signals_df

# Example execution flow:
# signals = generate_sma_signals(aapl_data)
# results = backtest_strategy(signals)
# print(f"Final Strategy Value: ${results['Cumulative_Strategy'].iloc[-1]:.2f}")
