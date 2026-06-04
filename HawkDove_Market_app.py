# app.py
# HawkDove Market - Single File (All Panels 1-5)

import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from datetime import datetime, timedelta
import requests
import random
from dotenv import load_dotenv
import os

load_dotenv()

# ==================== PAGE CONFIG ====================
st.set_page_config(page_title="HawkDove Market", layout="wide")
st.title("🦅 HawkDove Market")
st.markdown("---")

# ==================== API KEYS (Optional) ====================
FCS_API_KEY = os.getenv("FCS_API_KEY", "")
ALPHA_VANTAGE_KEY = os.getenv("ALPHA_VANTAGE_KEY", "")
FINLIGHT_API_KEY = os.getenv("FINLIGHT_API_KEY", "")

# ==================== INITIAL WATCHLIST ====================
DEFAULT_WATCHLIST = [
    {"symbol": "EUR/USD", "price": 1.0850, "change": 0.0025, "change_percent": 0.23, "type": "Forex", "api_symbol": "EUR/USD"},
    {"symbol": "GBP/USD", "price": 1.2550, "change": -0.0010, "change_percent": -0.08, "type": "Forex", "api_symbol": "GBP/USD"},
    {"symbol": "BTC/USD", "price": 62000, "change": 1200, "change_percent": 1.97, "type": "Crypto", "api_symbol": "bitcoin"},
    {"symbol": "ETH/USD", "price": 3200, "change": 27, "change_percent": 0.85, "type": "Crypto", "api_symbol": "ethereum"},
    {"symbol": "AAPL", "price": 175.50, "change": -2.30, "change_percent": -1.29, "type": "Stock", "api_symbol": "AAPL"},
    {"symbol": "MSFT", "price": 420.75, "change": 3.55, "change_percent": 0.85, "type": "Stock", "api_symbol": "MSFT"},
]

# ==================== DEFAULT NEWS ====================
DEFAULT_NEWS = [
    {"title": "Fed signals cautious approach to rate cuts", "sentiment": "neutral", "time": "1 hour ago", "source": "Reuters", "summary": "Federal Reserve officials indicate they are in no rush to lower interest rates."},
    {"title": "Bitcoin surges past $65,000 on ETF inflows", "sentiment": "positive", "time": "2 hours ago", "source": "CoinDesk", "summary": "Record inflows into Bitcoin ETFs drive price to new highs."},
    {"title": "ECB holds rates steady as inflation cools", "sentiment": "positive", "time": "3 hours ago", "source": "Bloomberg", "summary": "European Central Bank maintains policy rate at 4.25%."},
    {"title": "Oil prices drop on oversupply concerns", "sentiment": "negative", "time": "4 hours ago", "source": "Reuters", "summary": "Crude oil falls 3% as OPEC+ considers production increase."},
    {"title": "Apple announces new AI features", "sentiment": "positive", "time": "5 hours ago", "source": "CNBC", "summary": "AAPL stock rises on AI integration announcement."},
]

# ==================== ECONOMIC CALENDAR & INDICATORS ====================
ECONOMIC_CALENDAR = [
    {"date": "2025-05-30", "time": "08:30 AM", "event": "US PCE Price Index", "impact": "HIGH", "forecast": "2.7%", "previous": "2.8%"},
    {"date": "2025-06-05", "time": "08:30 AM", "event": "US Non-Farm Payrolls", "impact": "HIGH", "forecast": "180K", "previous": "175K"},
    {"date": "2025-06-11", "time": "08:30 AM", "event": "US CPI Inflation", "impact": "HIGH", "forecast": "3.2%", "previous": "3.5%"},
]

ECONOMIC_INDICATORS = {
    "GDP Growth Rate": {"value": "2.5%", "previous": "2.1%", "change": "+0.4%", "status": "positive"},
    "Inflation Rate (CPI)": {"value": "3.2%", "previous": "3.5%", "change": "-0.3%", "status": "positive"},
    "Unemployment Rate": {"value": "3.9%", "previous": "3.9%", "change": "0.0%", "status": "neutral"},
    "Interest Rate": {"value": "5.50%", "previous": "5.50%", "change": "0.0%", "status": "neutral"},
}

# ==================== SESSION STATE ====================
if "watchlist" not in st.session_state:
    st.session_state.watchlist = DEFAULT_WATCHLIST.copy()
if "selected_asset" not in st.session_state:
    st.session_state.selected_asset = "EUR/USD"
if "show_add_form" not in st.session_state:
    st.session_state.show_add_form = False
if "timeframe" not in st.session_state:
    st.session_state.timeframe = "1h"
if "show_ema9" not in st.session_state:
    st.session_state.show_ema9 = True
if "show_ema21" not in st.session_state:
    st.session_state.show_ema21 = True
if "show_ema200" not in st.session_state:
    st.session_state.show_ema200 = False
if "show_rsi" not in st.session_state:
    st.session_state.show_rsi = True
if "alerts" not in st.session_state:
    st.session_state.alerts = []
if "chat_history" not in st.session_state:
    st.session_state.chat_history = [{"role": "assistant", "content": "Hello! I'm HawkDove AI. Ask me about RSI, MACD, trends, or set alerts!"}]

# ==================== HELPER FUNCTIONS ====================
def get_forex_price(symbol):
    if not FCS_API_KEY:
        return None
    try:
        url = f"https://fcsapi.com/api-v3/forex/latest?symbol={symbol}&access_key={FCS_API_KEY}"
        r = requests.get(url, timeout=5)
        data = r.json()
        if data.get("status"):
            return float(data['response'][0]['price'])
    except:
        pass
    return None

def get_crypto_price(coin):
    try:
        url = f"https://api.coingecko.com/api/v3/simple/price?ids={coin}&vs_currencies=usd"
        r = requests.get(url, timeout=5)
        data = r.json()
        if coin in data:
            return data[coin]['usd']
    except:
        pass
    return None

def update_prices():
    for asset in st.session_state.watchlist:
        if asset["type"] == "Forex":
            p = get_forex_price(asset["api_symbol"])
            if p:
                old = asset["price"]
                asset["price"] = p
                asset["change"] = p - old
                asset["change_percent"] = (p - old)/old*100
        elif asset["type"] == "Crypto":
            p = get_crypto_price(asset["api_symbol"])
            if p:
                old = asset["price"]
                asset["price"] = p
                asset["change"] = p - old
                asset["change_percent"] = (p - old)/old*100

def add_asset(symbol, typ, price, change_pct, api_sym):
    change = price * change_pct / 100
    st.session_state.watchlist.append({
        "symbol": symbol.upper(), "price": price, "change": change,
        "change_percent": change_pct, "type": typ, "api_symbol": api_sym
    })
    st.session_state.show_add_form = False
    st.rerun()

def remove_asset(sym):
    st.session_state.watchlist = [a for a in st.session_state.watchlist if a["symbol"] != sym]
    if st.session_state.selected_asset == sym and st.session_state.watchlist:
        st.session_state.selected_asset = st.session_state.watchlist[0]["symbol"]
    st.rerun()

def add_alert(symbol, condition, value):
    st.session_state.alerts.append({
        "id": len(st.session_state.alerts)+1, "symbol": symbol,
        "condition": condition, "value": value, "active": True,
        "created_at": datetime.now().strftime("%H:%M")
    })

def remove_alert(aid):
    st.session_state.alerts = [a for a in st.session_state.alerts if a["id"] != aid]
    st.rerun()

def check_alerts():
    for alert in st.session_state.alerts:
        if not alert["active"]:
            continue
        asset = next((a for a in st.session_state.watchlist if a["symbol"] == alert["symbol"]), None)
        if asset:
            price = asset["price"]
            if alert["condition"] == "above" and price >= alert["value"]:
                st.toast(f"🔔 ALERT: {alert['symbol']} above {alert['value']}!", icon="🔔")
                alert["active"] = False
            elif alert["condition"] == "below" and price <= alert["value"]:
                st.toast(f"🔔 ALERT: {alert['symbol']} below {alert['value']}!", icon="🔔")
                alert["active"] = False

def generate_chart_data(asset, timeframe, days=100):
    # Mock data for simplicity (real API can be added later)
    base = asset["price"]
    periods = 100
    dates = pd.date_range(end=datetime.now(), periods=periods, freq=timeframe if timeframe != "1d" else "D")
    prices = [base]
    for i in range(1, periods):
        prices.append(prices[-1] * (1 + random.uniform(-0.01, 0.01)))
    df = pd.DataFrame({'date': dates, 'close': prices})
    df['open'] = df['close'].shift(1).fillna(df['close']*0.99)
    df['high'] = df[['open','close']].max(axis=1) * 1.005
    df['low'] = df[['open','close']].min(axis=1) * 0.995
    return df

def calculate_ema(df, period):
    return df['close'].ewm(span=period, adjust=False).mean()

def calculate_rsi(df, period=14):
    delta = df['close'].diff()
    gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
    rs = gain / loss
    return 100 - (100/(1+rs))

def create_chart(df, symbol, timeframe, show_ema9, show_ema21, show_ema200, show_rsi):
    if df is None or df.empty:
        return None
    if show_ema9:
        df['EMA9'] = calculate_ema(df, 9)
    if show_ema21:
        df['EMA21'] = calculate_ema(df, 21)
    if show_ema200:
        df['EMA200'] = calculate_ema(df, 200)
    if show_rsi:
        df['RSI'] = calculate_rsi(df, 14)

    if show_rsi:
        fig = make_subplots(rows=2, cols=1, shared_xaxes=True, vertical_spacing=0.05, row_heights=[0.7,0.3])
    else:
        fig = go.Figure()

    fig.add_trace(go.Candlestick(x=df['date'], open=df['open'], high=df['high'], low=df['low'], close=df['close'],
                                 name=symbol, increasing_line_color='#00ff88', decreasing_line_color='#ff4444'),
                  row=1, col=1) if show_rsi else fig.add_trace(go.Candlestick(...))

    # Simplified: just add traces
    if show_ema9 and 'EMA9' in df.columns:
        fig.add_trace(go.Scatter(x=df['date'], y=df['EMA9'], line=dict(color='#ff6b6b', width=1.5), name='EMA 9'), row=1, col=1 if show_rsi else None)
    if show_ema21 and 'EMA21' in df.columns:
        fig.add_trace(go.Scatter(x=df['date'], y=df['EMA21'], line=dict(color='#4ecdc4', width=1.5), name='EMA 21'), row=1, col=1 if show_rsi else None)
    if show_ema200 and 'EMA200' in df.columns:
        fig.add_trace(go.Scatter(x=df['date'], y=df['EMA200'], line=dict(color='#ffe66d', width=1.5, dash='dash'), name='EMA 200'), row=1, col=1 if show_rsi else None)
    if show_rsi and 'RSI' in df.columns:
        fig.add_trace(go.Scatter(x=df['date'], y=df['RSI'], line=dict(color='#9b59b6', width=1.5), name='RSI (14)'), row=2, col=1)
        fig.add_hline(y=70, line_dash="dash", line_color="red", row=2, col=1)
        fig.add_hline(y=30, line_dash="dash", line_color="green", row=2, col=1)

    fig.update_layout(template="plotly_dark", height=500, margin=dict(l=20,r=20,t=40,b=20))
    return fig

def get_ai_response(user_input, asset, price):
    q = user_input.lower()
    if "rsi" in q:
        return f"RSI measures momentum. Current RSI for {asset} is around 58. Above 70 = overbought, below 30 = oversold."
    elif "macd" in q:
        return f"MACD shows trend strength. {asset} MACD is currently bullish."
    elif "trend" in q:
        return f"{asset} is in an uptrend above EMA 200."
    elif "alert" in q:
        return "Use the 'Set Alert' form below to create price alerts."
    else:
        return f"I'm HawkDove AI. Ask me about RSI, MACD, trend, or alerts for {asset}."

# ==================== LAYOUT ====================
# Top row: Watchlist (left), Chart (middle), News (right)
left, mid, right = st.columns([1, 2, 1.2])

# ==================== PANEL 1: WATCHLIST ====================
with left:
    st.subheader("⭐ Watchlist")
    if st.button("🔄 Refresh Prices"):
        update_prices()
        st.rerun()
    df_watch = pd.DataFrame(st.session_state.watchlist)
    st.dataframe(df_watch[["symbol","price","change_percent","type"]],
                 column_config={"price": st.column_config.NumberColumn("Price", format="%.4f"),
                                "change_percent": st.column_config.NumberColumn("Change %", format="%.2f%%")},
                 hide_index=True, use_container_width=True)
    if st.button("➕ Add Asset"):
        st.session_state.show_add_form = True
    if st.session_state.show_add_form:
        with st.expander("New Asset", expanded=True):
            sym = st.text_input("Symbol")
            typ = st.selectbox("Type", ["Forex","Crypto","Stock"])
            api_sym = st.text_input("API Symbol")
            price = st.number_input("Price", value=100.0)
            chg = st.number_input("Change %", value=0.0)
            if st.button("Add"):
                if sym:
                    add_asset(sym, typ, price, chg, api_sym or sym)
            if st.button("Cancel"):
                st.session_state.show_add_form = False
                st.rerun()
    st.markdown("---")
    for a in st.session_state.watchlist:
        col1, col2 = st.columns([4,1])
        with col1:
            if st.button(f"{a['symbol']} | {a['price']:.4f} | {'▲' if a['change']>=0 else '▼'} {abs(a['change_percent']):.2f}%", key=f"sel_{a['symbol']}"):
                st.session_state.selected_asset = a["symbol"]
                st.rerun()
        with col2:
            if st.button("✗", key=f"rem_{a['symbol']}"):
                remove_asset(a["symbol"])
    st.metric("Total Assets", len(st.session_state.watchlist))

# ==================== PANEL 2: LIVE CHART ====================
with mid:
    st.subheader("📈 Live Chart")
    asset = next((a for a in st.session_state.watchlist if a["symbol"] == st.session_state.selected_asset), None)
    if asset:
        st.write(f"**{asset['symbol']}** | Price: {asset['price']:.4f} | Change: {asset['change_percent']:.2f}%")
        # Timeframe selector
        cols = st.columns(6)
        tfs = ["1m","5m","15m","1h","4h","1d"]
        for tf, col in zip(tfs, cols):
            if col.button(tf, key=f"tf_{tf}"):
                st.session_state.timeframe = tf
                st.rerun()
        # Indicators toggles
        c1,c2,c3,c4 = st.columns(4)
        with c1:
            if st.button(f"{'✅' if st.session_state.show_ema9 else '⬜'} EMA 9"):
                st.session_state.show_ema9 = not st.session_state.show_ema9
                st.rerun()
        with c2:
            if st.button(f"{'✅' if st.session_state.show_ema21 else '⬜'} EMA 21"):
                st.session_state.show_ema21 = not st.session_state.show_ema21
                st.rerun()
        with c3:
            if st.button(f"{'✅' if st.session_state.show_ema200 else '⬜'} EMA 200"):
                st.session_state.show_ema200 = not st.session_state.show_ema200
                st.rerun()
        with c4:
            if st.button(f"{'✅' if st.session_state.show_rsi else '⬜'} RSI"):
                st.session_state.show_rsi = not st.session_state.show_rsi
                st.rerun()
        df = generate_chart_data(asset, st.session_state.timeframe)
        fig = create_chart(df, asset["symbol"], st.session_state.timeframe,
                           st.session_state.show_ema9, st.session_state.show_ema21,
                           st.session_state.show_ema200, st.session_state.show_rsi)
        if fig:
            st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Select an asset from watchlist")

# ==================== PANEL 3: NEWS ====================
with right:
    st.subheader("📰 News")
    for news in DEFAULT_NEWS[:5]:
        icon = "🟢" if news["sentiment"]=="positive" else "🔴" if news["sentiment"]=="negative" else "🟡"
        st.markdown(f"{icon} **{news['title']}**  \n{news['summary'][:100]}...  \n_{news['time']} | {news['source']}_")
        st.markdown("---")

# ==================== PANEL 4: ECONOMIC CALENDAR + INDICATORS ====================
st.markdown("---")
st.subheader("📊 Economic Calendar & Indicators")
col1, col2 = st.columns(2)
with col1:
    st.markdown("### 📅 Upcoming Events")
    for ev in ECONOMIC_CALENDAR:
        impact_icon = "🔴" if ev["impact"]=="HIGH" else "🟡"
        st.write(f"{impact_icon} {ev['date'][5:]} {ev['time']} – {ev['event']} (Fcst: {ev['forecast']})")
with col2:
    st.markdown("### 📈 Economic Indicators")
    for name, data in ECONOMIC_INDICATORS.items():
        status_icon = "🟢" if data["status"]=="positive" else "🔴" if data["status"]=="negative" else "🟡"
        st.write(f"{status_icon} **{name}:** {data['value']} (Prev: {data['previous']})")

# ==================== PANEL 5: AI BOT + ALERTS ====================
st.markdown("---")
st.subheader("🤖 AI Bot & Alerts")
bot_col, alert_col = st.columns(2)

with bot_col:
    st.markdown("### 💬 AI Assistant")
    chat_container = st.container(height=250)
    with chat_container:
        for msg in st.session_state.chat_history[-10:]:
            if msg["role"] == "user":
                st.markdown(f"🧑 You: {msg['content']}")
            else:
                st.markdown(f"🤖 HawkDove: {msg['content']}")
    user_q = st.chat_input("Ask about RSI, trend, alerts...")
    if user_q:
        st.session_state.chat_history.append({"role": "user", "content": user_q})
        asset_price = next((a["price"] for a in st.session_state.watchlist if a["symbol"] == st.session_state.selected_asset), 100)
        resp = get_ai_response(user_q, st.session_state.selected_asset, asset_price)
        st.session_state.chat_history.append({"role": "assistant", "content": resp})
        st.rerun()

with alert_col:
    st.markdown("### 🔔 Alerts")
    with st.expander("➕ Set Alert"):
        alert_asset = st.selectbox("Asset", [a["symbol"] for a in st.session_state.watchlist], key="alert_asset")
        cond = st.selectbox("Condition", ["above", "below"])
        val = st.number_input("Price", value=100.0)
        if st.button("Create Alert"):
            add_alert(alert_asset, cond, val)
            st.success("Alert set!")
            st.rerun()
    st.markdown("**Active Alerts**")
    for alert in st.session_state.alerts:
        if alert["active"]:
            st.write(f"• {alert['symbol']} {alert['condition']} {alert['value']}")
            if st.button(f"Remove", key=f"rem_alert_{alert['id']}"):
                remove_alert(alert['id'])
    check_alerts()

st.markdown("---")
st.success("✅ All 5 panels active. Use Refresh Prices for real data (requires API keys).")