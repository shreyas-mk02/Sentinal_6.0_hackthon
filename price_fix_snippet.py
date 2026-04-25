import yfinance as yf
import pandas as pd


def get_last_close_and_change(symbol: str):
    try:
        hist = yf.Ticker(symbol).history(period="5d", interval="1d")
        if hist is not None and not hist.empty and len(hist) >= 2:
            last_close = float(hist["Close"].iloc[-1])
            prev_close = float(hist["Close"].iloc[-2])
            change_pct = ((last_close - prev_close) / prev_close * 100) if prev_close else 0.0
            volume = int(hist["Volume"].iloc[-1]) if "Volume" in hist.columns else None
            return last_close, change_pct, volume
        if hist is not None and not hist.empty:
            last_close = float(hist["Close"].iloc[-1])
            volume = int(hist["Volume"].iloc[-1]) if "Volume" in hist.columns else None
            return last_close, None, volume
    except Exception:
        pass
    return None, None, None

# Replace old styler line with this
# st.dataframe(df_movers.style.map(color_change, subset=["Change %"]), use_container_width=True)

# Use this for index cards
# indices = {"NIFTY 50":"^NSEI", "SENSEX":"^BSESN", "NIFTY BANK":"^NSEBANK", "NIFTY IT":"^CNXIT", "INDIA VIX":"^INDIAVIX"}
# for name, sym in indices.items():
#     last, change, _ = get_last_close_and_change(sym)
#     value_str = f"{last:,.2f}" if last is not None else "N/A"
#     change_str = f"{change:+.2f}%" if change is not None else "N/A"

# Use this for movers rows
# last, change, volume = get_last_close_and_change("RELIANCE.NS")
# row = {
#   "Symbol": "RELIANCE",
#   "Price (₹)": round(last, 2) if last is not None else "N/A",
#   "Change %": round(change, 2) if change is not None else "N/A",
#   "Volume": f"{volume:,}" if volume is not None else "N/A",
# }
