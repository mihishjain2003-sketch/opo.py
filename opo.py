# app.py
import streamlit as st
import pandas as pd
import yfinance as yf
import feedparser
from datetime import date, timedelta

st.set_page_config(page_title="Nifty & Sensex Dashboard", layout="wide")
st.title("📊 Nifty 50 & Sensex Dashboard")

# --- Settings
INDEXES = {
    "Nifty 50": "^NSEI",
    "Sensex": "^BSESN"
}

# --- Helper: download index data
@st.cache_data
def get_index_history(ticker, period="6mo", interval="1d"):
    t = yf.Ticker(ticker)
    hist = t.history(period=period, interval=interval)
    hist.index = hist.index.tz_localize(None)
    return hist

# --- Show index cards
cols = st.columns(len(INDEXES))
for col, (name, ticker) in zip(cols, INDEXES.items()):
    with col:
        data = get_index_history(ticker, period="5d", interval="1d")
        if not data.empty:
            last = data['Close'].iloc[-1]
            prev = data['Close'].iloc[-2] if len(data) > 1 else last
            change = last - prev
            pct = (change / prev) * 100 if prev != 0 else 0
            st.metric(label=f"{name} ({ticker})", value=f"{last:,.2f}", delta=f"{pct:.2f}%")
        else:
            st.write(f"No data for {ticker}")

# --- Choose index to plot
st.markdown("---")
selected_index = st.selectbox("Select index to view history", list(INDEXES.keys()), index=0)
period = st.selectbox("Period", ["1mo", "3mo", "6mo", "1y", "2y"], index=2)
interval = st.selectbox("Interval", ["1d", "1wk", "1mo"], index=0)

hist = get_index_history(INDEXES[selected_index], period=period, interval=interval)
st.line_chart(hist['Close'])

# --- Constituents section
st.markdown("---")
st.header("🏢 Nifty 50 Constituents (Example)")

nifty_example = [
    "RELIANCE.NS","HDFCBANK.NS","ICICIBANK.NS","TCS.NS","INFY.NS","KOTAKBANK.NS",
    "HINDUNILVR.NS","SBIN.NS","LT.NS","AXISBANK.NS"
]

@st.cache_data
def fetch_quotes(ticker_list):
    df = yf.download(ticker_list, period="5d", interval="1d", progress=False)
    if isinstance(df.columns, pd.MultiIndex):
        closes = df['Close'].iloc[-1]
    else:
        closes = df['Close']
    return closes

demo_list = nifty_example[:10]
with st.spinner("Fetching latest prices..."):
    closes = fetch_quotes(demo_list)

prices_df = pd.DataFrame({
    "Ticker": list(closes.index),
    "Last Close": [f"{v:,.2f}" for v in closes.values]
})
st.dataframe(prices_df)

# --- Nifty News Section ---
st.markdown("---")
st.header("📰 Latest News Related to Nifty 50 Stocks")

@st.cache_data(ttl=3600)
def fetch_nifty_news():
    # You can change or add more financial RSS feeds
    feeds = [
        "https://economictimes.indiatimes.com/markets/rssfeeds/1977021501.cms",
        "https://www.moneycontrol.com/rss/MCtopnews.xml",
        "https://www.business-standard.com/rss/markets-106.rss"
    ]
    all_items = []
    for url in feeds:
        feed = feedparser.parse(url)
        for entry in feed.entries[:10]:
            all_items.append({
                "title": entry.title,
                "link": entry.link,
                "published": entry.get("published", "")
            })
    return all_items

news_items = fetch_nifty_news()

for item in news_items:
    st.markdown(f"🔹 **[{item['title']}]({item['link']})**")
    if item['published']:
        st.caption(f"🕒 {item['published']}")
    st.write("")

st.markdown(
    "*Note:* This demo uses Yahoo Finance for prices and public RSS feeds for news. "
    "For real-time updates or authenticated APIs, consider NSE or broker-provided data."
)
