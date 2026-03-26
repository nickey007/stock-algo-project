import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import yfinance as yf

# Download data
data = yf.download("AAPL", period="6mo")

# Fix columns if needed
if isinstance(data.columns, pd.MultiIndex):
    data.columns = data.columns.get_level_values(0)

data['Close'] = pd.to_numeric(data['Close'], errors='coerce')

# Moving averages
data['MA_10'] = data['Close'].rolling(window=10).mean()
data['MA_30'] = data['Close'].rolling(window=30).mean()

# RSI
delta = data['Close'].diff()
gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
rs = gain / loss
data['RSI'] = 100 - (100 / (1 + rs))

# Signal
data['Signal'] = 0
data.loc[(data['MA_10'] > data['MA_30']) & (data['RSI'] < 70), 'Signal'] = 1

# Returns
data['Returns'] = data['Close'].pct_change()
data['Strategy'] = 0.0

# Stop loss
stop_loss = -0.02
position = 0

for i in range(1, len(data)):
    if data['Signal'].iloc[i-1] == 1:
        position = 1
    else:
        position = 0

    daily_return = data['Returns'].iloc[i]

    if pd.notna(daily_return) and daily_return < stop_loss:
        position = 0

    data.loc[data.index[i], 'Strategy'] = position * daily_return if pd.notna(daily_return) else 0.0

# Clean data
clean_data = data.dropna(subset=['Returns', 'Strategy']).copy()

# Cumulative returns
clean_data['Cumulative Market'] = (1 + clean_data['Returns']).cumprod()
clean_data['Cumulative Strategy'] = (1 + clean_data['Strategy']).cumprod()

# Plot
plt.figure(figsize=(12,6))
plt.plot(clean_data['Cumulative Market'], label='Market Return')
plt.plot(clean_data['Cumulative Strategy'], label='Strategy Return')
plt.legend()
plt.title("Trading Strategy vs Market")
plt.show()
