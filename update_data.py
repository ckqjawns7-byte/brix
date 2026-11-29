import json
import yfinance as yf
import pandas as pd

# 1. 메인 36년 시뮬레이터 & 마켓 히트맵 58종목 + 글로벌 지수/원자재/코인 전체
WEEKLY_TICKERS = {
    "SPX": "^GSPC", "NDX": "^NDX", "DJI": "^DJI", "KOSPI": "^KS11", "BTC": "BTC-USD",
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

# 모의투자 & 상단 6대 지수 보드 추가 심볼
EXTRA_DAILY = {
    "VIX": "^VIX", "SPY": "SPY", "QQQ": "QQQ", "PLTR": "PLTR",
    "TQQQ": "TQQQ", "SOXL": "SOXL", "RUT": "^RUT",
    "KOSDAQ": "^KQ11", "N225": "^N225", "DXY": "DX-Y.NYB",
    "TLT": "TLT", "GLD": "GLD"
}


def get_close_series(df):
    c = df["Close"].dropna()
    return c.iloc[:, 0] if isinstance(c, pd.DataFrame) else c


def main():
    # 1) 1990~현재 주간 시뮬레이션 데이터 수집
    vix_s = get_close_series(yf.download("^VIX", start="1990-01-01", interval="1wk", progress=False))
    idx = vix_s.index
    spx_s = get_close_series(yf.download("^GSPC", start="1990-01-01", interval="1wk", progress=False)).reindex(idx).ffill().bfill()

    prices = {"SPX": [round(float(x), 2) for x in spx_s.values]}
    for key, sym in WEEKLY_TICKERS.items():
        if key == "SPX":
            continue
        try:
            s = get_close_series(yf.download(sym, start="1990-01-01", interval="1wk", progress=False)).reindex(idx).ffill()
            first_valid = s.first_valid_index()
            if first_valid is not None:
                scale = float(s.loc[first_valid]) / max(1e-6, float(spx_s.loc[first_valid]))
                s = s.fillna(spx_s * scale)
                prices[key] = [round(float(x), 2) for x in s.values]
        except Exception as e:
            print(f"Skip weekly {key}: {e}")

    # 2) 전 종목(히트맵 58종 + 글로벌 지수/원자재/코인/모의투자 26종 + VIX) 직전 종가(1D) 수집
    daily_symbols = {**WEEKLY_TICKERS, **EXTRA_DAILY}
    daily_q = {}
    latest_date = ""
    for key, sym in daily_symbols.items():
        try:
            d = get_close_series(yf.download(sym, period="7d", interval="1d", progress=False))
            if len(d) >= 2:
                last_p = float(d.iloc[-1])
                prev_p = float(d.iloc[-2])
                chg = (last_p / prev_p - 1.0) if prev_p > 0 else 0.0
                daily_q[key] = {"p": round(last_p, 2), "c": round(chg, 4)}
                if key == "SPX":
                    latest_date = d.index[-1].strftime("%Y-%m-%d")
        except Exception as e:
            print(f"Skip daily {key}: {e}")

    out = {
        "start": int(idx[0].year),
        "updated": latest_date,
        "vix": [round(float(x), 2) for x in vix_s.values],
        "prices": prices,
        "daily": {"date": latest_date, "q": daily_q}
    }
    with open("data.json", "w", encoding="utf-8") as f:
        json.dump(out, f, separators=(",", ":"))
    print(f"Updated data.json: {len(out['vix'])} weeks, {len(prices)} weekly, {len(daily_q)} daily ({latest_date})")


if __name__ == "__main__":
    main()
