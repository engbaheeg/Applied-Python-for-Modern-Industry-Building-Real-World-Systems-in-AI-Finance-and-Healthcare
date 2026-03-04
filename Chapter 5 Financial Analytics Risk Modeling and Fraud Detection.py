
# =========================
# Section 5.1: Handling Time-Series Data for Market Forecasting
# =========================
import pandas as pd
from statsmodels.tsa.holtwinters import SimpleExpSmoothing
import numpy as np

# Simulating 30 days of stock closing prices
np.random.seed(42)
dates = pd.date_range(start='2026-01-01', periods=30, freq='B')
prices = np.random.normal(loc=150, scale=5, size=30).cumsum()

# Create a DataFrame and set the DatetimeIndex
df = pd.DataFrame({'Close': prices}, index=dates)

# Calculate a 5-day Simple Moving Average (SMA)
df['SMA_5'] = df['Close'].rolling(window=5).mean()

# Fit an Exponential Smoothing model for forecasting
model = SimpleExpSmoothing(df['Close'], initialization_method="estimated").fit()
df['Forecast'] = model.fittedvalues

print(df.tail())

# =========================
# Section 5.2: Building a Real-Time Fraud Detection Engine
# =========================
import pandas as pd
from sklearn.ensemble import IsolationForest

# Simulating transaction data: [Transaction_Amount, Location_Distance_KM]
transactions = pd.DataFrame({
    'Amount': [25.0, 45.0, 15.5, 30.0, 8500.0, 22.0, 18.0, 9100.0, 20.0],
    'Distance': [5, 10, 2, 8, 5000, 3, 1, 4800, 4]
})

# Initialize the Isolation Forest model
# contamination=0.2 tells the model we expect roughly 20% anomalies
fraud_model = IsolationForest(contamination=0.2, random_state=42)

# Fit the model and predict anomalies
# Returns -1 for outliers (fraud) and 1 for inliers (normal)
transactions['Fraud_Flag'] = fraud_model.fit_predict(transactions)

# Filter and display the detected fraudulent transactions
detected_fraud = transactions[transactions['Fraud_Flag'] == -1]
print("Flagged Transactions for Review:")
print(detected_fraud)

# =========================
# Section 5.3: Portfolio Optimization Using Python Libraries
# =========================
import numpy as np
from scipy.optimize import minimize

# Expected returns and covariance matrix for 3 hypothetical assets
returns = np.array([0.12, 0.08, 0.04])
cov_matrix = np.array([
    [0.04, 0.01, 0.00],
    [0.01, 0.02, 0.00],
    [0.00, 0.00, 0.01]
])

# Objective function: Calculate the negative Sharpe Ratio (to minimize it)
def negative_sharpe(weights):
    portfolio_return = np.sum(returns * weights)
    portfolio_volatility = np.sqrt(np.dot(weights.T, np.dot(cov_matrix, weights)))
    return - (portfolio_return / portfolio_volatility)

# Constraints: Weights must sum to 1.0 (100% of portfolio)
constraints = ({'type': 'eq', 'fun': lambda x: np.sum(x) - 1})
bounds = tuple((0, 1) for _ in range(3))
initial_weights = np.array([0.33, 0.33, 0.34])

# Run the optimization
optimized = minimize(negative_sharpe, initial_weights, method='SLSQP', 
                     bounds=bounds, constraints=constraints)

print("Optimized Asset Weights:", np.round(optimized.x, 3))

# =========================
# Section 5.4: Visualizing Financial Insights with Interactive Dashboards
# =========================
# To run this, save as app.py and execute: streamlit run app.py
import streamlit as st
import pandas as pd
import numpy as np

st.title("Financial Risk & Portfolio Dashboard")
st.sidebar.header("Portfolio Parameters")

# Interactive slider for risk tolerance
risk_tolerance = st.sidebar.slider("Risk Tolerance Level", 1, 10, 5)

st.write(f"Displaying optimal allocation for Risk Level: {risk_tolerance}")

# Simulating data visualization
chart_data = pd.DataFrame(
    np.random.randn(20, 3) * risk_tolerance,
    columns=['Tech', 'Healthcare', 'Bonds']
)

st.line_chart(chart_data)

st.success("Dashboard successfully connected to real-time risk models.")
