import streamlit as st
import yfinance as yf
import ta
import pandas as pd
import threading
import time

# Function to get Nifty 500 Tickers
@st.cache_data(ttl=86400)
def get_nifty_500_tickers():
    # Example placeholder list; in a real scenario, fetch this from a CSV
    # or NSE website as shown in previous steps.
    return ["RELIANCE.NS", "TCS.NS", "INFY.NS", "HDFC.NS", "SBIN.NS"] 

# Indicator logic for a single stock
def analyze_stock(ticker, results):
    try:
        # Use a short interval for intraday
        data = yf.download(ticker, period="1d", interval="15m", multi_level_index=False, progress=False)
        if data.empty: return
        
        # Calculations
        c_price = data['Close'].iloc[-1]
        ema20 = ta.trend.ema_indicator(data['Close'], window=20).iloc[-1]
        rsi = ta.momentum.rsi(data['Close'], window=14).iloc[-1]
        
        # Strategy Logic
        if c_price > ema20 and rsi < 40:
            results.append({
                "Ticker": ticker, 
                "Signal": "BUY", 
                "Price": f"{c_price:.2f}",
                "Reason": f"Price {c_price:.2f} > EMA {ema20:.2f} & RSI {rsi:.2f} < 40"
            })
    except:
        pass

# UI and Execution
st.title("🚀 Nifty 500 Auto-Scanner")

if st.button("Start Scan"):
    tickers = get_nifty_500_tickers()
    results = []
    threads = []
    
    # Using multithreading to speed up downloads
    for ticker in tickers:
        t = threading.Thread(target=analyze_stock, args=(ticker, results))
        t.start()
        threads.append(t)
        
    for t in threads:
        t.join()
        
    if results:
        st.table(pd.DataFrame(results))
    else:
        st.write("No signals matching criteria found.")
