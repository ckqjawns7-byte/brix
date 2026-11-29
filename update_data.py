import json
import yfinance as yf
import pandas as pd

TICKERS = {
    "SPX": "^GSPC", "NDX": "^NDX",
    "NVDA": "NVDA", "AAPL": "AAPL", "MSFT": "MSFT", "GOOGL": "GOOGL", "AMZN": "AMZN",
    "META": "META", "TSLA": "TSLA", "ORCL": "ORCL", "CRM": "CRM", "ADBE": "ADBE",
    "AVGO": "AVGO", "AMD": "AMD", "INTC": "INTC", "QCOM": "QCOM", "TSM": "TSM",
    "MU": "MU", "TXN": "TXN", "AMAT": "AMAT",
    "JPM": "JPM", "BAC": "BAC", "GS": "GS", "V": "V", "MA": "MA", "BRK-B": "BRK-B",
    "C": "C", "WFC": "WFC",
    "LLY": "LLY", "JNJ": "JNJ", "UNH": "UNH", "PFE": "PFE", "MRK": "MRK",
    "ABBV": "ABBV", "AMGN": "AMGN", "TMO": "TMO",
    "WMT": "WMT", "COST": "COST", "KO": "KO", "PEP": "PEP", "MCD": "MCD",
    "NKE": "NKE", "PG": "PG", "SBUX": "SBUX", "HD": "HD",
    "XOM": "XOM", "CVX": "CVX", "CAT": "CAT", "GE": "GE", "BA": "BA",
    "HON": "HON", "UPS": "UPS", "LMT": "LMT",
    "DIS": "DIS", "NFLX": "NFLX", "VZ": "VZ", "T": "T", "CMCSA": "CMCSA"
}

def main():
    vix_df = yf.download("^VIX", start="1990-01-01", interval="1wk", progress=False)["Close"].dropna()
    if isinstance(vix_df, pd.DataFrame):
        vix_df = vix_df.iloc[:, 0]
    idx = vix_df.index

    spx_df = yf.download("^GSPC", start="1990-01-01", interval="1wk", progress=False)["Close"].reindex(idx).ffill().bfill()
    if isinstance(spx_df, pd.DataFrame):
        spx_df = spx_df.iloc[:, 0]

    prices = {"SPX": [round(float(x), 2) for x in spx_df.values]}
    for key, sym in TICKERS.items():
        if key == "SPX":
            continue
        try:
            df = yf.download(sym, start="1990-01-01", interval="1wk", progress=False)["Close"]
            if isinstance(df, pd.DataFrame):
                df = df.iloc[:, 0]
            s = df.reindex(idx).ffill()
            # 상장 전 구간은 S&P 500 비율로 자연스럽게 역산 보정
            first_valid = s.first_valid_index()
            if first_valid is not None:
                scale = float(s.loc[first_valid]) / max(1e-6, float(spx_df.loc[first_valid]))
                s = s.fillna(spx_df * scale)
                prices[key] = [round(float(x), 2) for x in s.values]
        except Exception as e:
            print(f"Skip {key}: {e}")

    out = {
        "start": int(idx[0].year),
        "vix": [round(float(x), 2) for x in vix_df.values],
        "prices": prices
    }
    with open("data.json", "w", encoding="utf-8") as f:
        json.dump(out, f, separators=(",", ":"))
    print(f"Updated data.json: {len(out['vix'])} weeks, {len(prices)} tickers")

if __name__ == "__main__":
    main()
