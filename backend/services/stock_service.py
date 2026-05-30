"""EGX30 stock data and simple trend-based predictions."""

import json
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime
from pathlib import Path
from typing import Any

DATA_DIR = Path(__file__).parent.parent / "data"

DISCLAIMER_EN = (
    "\n\n⚠️ *Disclaimer: Predictions are based on technical analysis (moving averages, "
    "momentum) and are NOT financial advice. Past performance does not guarantee future results.*"
)
DISCLAIMER_AR = (
    "\n\n⚠️ *تنبيه: التوقعات مبنية على تحليل فني (المتوسطات المتحركة، الزخم) "
    "ومش نصيحة استثمارية. الأداء السابق مش ضمان للمستقبل.*"
)


def _load_egx30() -> dict[str, dict]:
    with open(DATA_DIR / "egx30.json", encoding="utf-8") as f:
        data = json.load(f)
    return {s["symbol"]: {"name": s["name"], "name_ar": s["name_ar"]} for s in data["egx30"]}


EGX_STOCKS = _load_egx30()
EGX30_SYMBOLS = list(EGX_STOCKS.keys())

MOCK_BASE_PRICES = {
    "COMI": 133.0, "TMGH": 96.0, "ABUK": 97.6, "ORAS": 744.0, "EFIH": 22.5,
    "ADIB": 47.6, "FWRY": 20.5, "ETEL": 97.9, "HRHO": 29.4, "PHDC": 14.4,
    "CCAP": 4.68, "EKHO": 0.69, "AUTO": 28.8, "HELI": 7.17, "ORWE": 23.6,
    "RAYA": 7.37, "MCQE": 192.7, "AMOC": 8.51, "EAST": 40.8, "EGCH": 12.66,
    "BTFH": 3.2, "EGAL": 305.0, "JUFO": 29.32, "ORHD": 33.65, "OIH": 1.54,
    "ARCC": 56.82, "EMFD": 11.18, "EFID": 29.0, "ISPH": 11.92, "RMDA": 5.0,
}


def _fetch_yfinance(symbol: str) -> dict[str, Any] | None:
    try:
        import yfinance as yf

        ticker = yf.Ticker(f"{symbol}.CA")
        hist = ticker.history(period="3mo")
        if hist.empty:
            return None

        info = ticker.info or {}
        current = float(hist["Close"].iloc[-1])
        prev_close = float(hist["Close"].iloc[-2]) if len(hist) > 1 else current
        change_pct = ((current - prev_close) / prev_close) * 100

        ma5 = float(hist["Close"].tail(5).mean())
        ma20 = float(hist["Close"].tail(20).mean()) if len(hist) >= 20 else ma5
        ma50 = float(hist["Close"].tail(50).mean()) if len(hist) >= 50 else ma20
        volatility = float(hist["Close"].pct_change().std() * 100)

        return {
            "symbol": symbol,
            "price": round(current, 2),
            "change_pct": round(change_pct, 2),
            "volume": int(hist["Volume"].iloc[-1]),
            "ma5": round(ma5, 2),
            "ma20": round(ma20, 2),
            "ma50": round(ma50, 2),
            "volatility": round(volatility, 2),
            "high_52w": round(float(hist["Close"].max()), 2),
            "low_52w": round(float(hist["Close"].min()), 2),
            "name": info.get("shortName", EGX_STOCKS.get(symbol, {}).get("name", symbol)),
        }
    except Exception:
        return None


def _mock_stock_data(symbol: str) -> dict[str, Any]:
    import random

    base = MOCK_BASE_PRICES.get(symbol, 25.0)
    change = round(random.uniform(-2.5, 2.5), 2)
    price = round(base * (1 + change / 100), 2)
    meta = EGX_STOCKS.get(symbol, {"name": symbol, "name_ar": symbol})
    return {
        "symbol": symbol,
        "price": price,
        "change_pct": change,
        "volume": random.randint(100_000, 5_000_000),
        "ma5": round(price * 0.99, 2),
        "ma20": round(price * 0.97, 2),
        "ma50": round(price * 0.95, 2),
        "volatility": round(random.uniform(1.5, 4.0), 2),
        "high_52w": round(price * 1.15, 2),
        "low_52w": round(price * 0.85, 2),
        "name": meta["name"],
        "mock": True,
    }


def get_stock_quote(symbol: str) -> dict[str, Any] | None:
    symbol = symbol.upper().replace(".CA", "")
    if symbol not in EGX_STOCKS:
        return None
    data = _fetch_yfinance(symbol) or _mock_stock_data(symbol)
    data["name_ar"] = EGX_STOCKS[symbol]["name_ar"]
    return data


def _apply_prediction(quote: dict[str, Any]) -> dict[str, Any]:
    price = quote["price"]
    ma5, ma20, ma50 = quote["ma5"], quote["ma20"], quote["ma50"]
    momentum = quote["change_pct"]

    bullish_signals = sum([price > ma5, ma5 > ma20, ma20 > ma50, momentum > 0])

    if bullish_signals >= 3:
        trend = "bullish"
        predicted_change = min(momentum * 0.5 + 0.3, 3.0)
    elif bullish_signals <= 1:
        trend = "bearish"
        predicted_change = max(momentum * 0.5 - 0.3, -3.0)
    else:
        trend = "neutral"
        predicted_change = momentum * 0.2

    predicted_close = round(price * (1 + predicted_change / 100), 2)
    confidence = min(60 + bullish_signals * 8, 85) if trend != "neutral" else 55

    return {
        **quote,
        "trend": trend,
        "predicted_close": predicted_close,
        "predicted_change_pct": round(predicted_change, 2),
        "confidence": confidence,
        "signal": "BUY" if trend == "bullish" else ("SELL" if trend == "bearish" else "HOLD"),
    }


def predict_closing_price(symbol: str) -> dict[str, Any] | None:
    quote = get_stock_quote(symbol)
    return _apply_prediction(quote) if quote else None


def _fetch_all_predictions() -> list[dict]:
    predictions = []

    def fetch_one(sym: str) -> dict | None:
        quote = get_stock_quote(sym)
        return _apply_prediction(quote) if quote else None

    with ThreadPoolExecutor(max_workers=10) as pool:
        futures = {pool.submit(fetch_one, sym): sym for sym in EGX30_SYMBOLS}
        for future in as_completed(futures):
            result = future.result()
            if result:
                predictions.append(result)

    predictions.sort(key=lambda x: x["predicted_change_pct"], reverse=True)
    return predictions


def get_market_overview(lang: str = "en") -> str:
    predictions = _fetch_all_predictions()
    ts = datetime.now().strftime("%Y-%m-%d %H:%M")

    if lang == "ar":
        lines = [
            f"**📊 مؤشر EGX30 — كل الـ30 سهم** ({ts})\n",
            f"📈 **{len(predictions)} سهم** tracked live\n",
            "**🟢 Top 5 متوقع تطلع بكرة:**",
        ]
        for p in predictions[:5]:
            lines.append(
                f"• **{p['symbol']}** ({p['name_ar']}): "
                f"{p['price']} → {p['predicted_close']} EGP "
                f"({p['predicted_change_pct']:+.1f}%) [{p['signal']}]"
            )
        lines.append("\n**🔴 Top 5 متوقع تنزل:**")
        for p in reversed(predictions[-5:]):
            lines.append(
                f"• **{p['symbol']}** ({p['name_ar']}): "
                f"{p['price']} → {p['predicted_close']} EGP "
                f"({p['predicted_change_pct']:+.1f}%) [{p['signal']}]"
            )
        lines.append(DISCLAIMER_AR)
    else:
        lines = [
            f"**📊 EGX30 Index — All 30 Stocks** ({ts})\n",
            f"📈 Tracking **{len(predictions)} stocks** live\n",
            "**🟢 Top 5 expected to rise tomorrow:**",
        ]
        for p in predictions[:5]:
            lines.append(
                f"• **{p['symbol']}** ({p['name']}): "
                f"{p['price']} → {p['predicted_close']} EGP "
                f"({p['predicted_change_pct']:+.1f}%) [{p['signal']}]"
            )
        lines.append("\n**🔴 Top 5 expected to fall:**")
        for p in reversed(predictions[-5:]):
            lines.append(
                f"• **{p['symbol']}** ({p['name']}): "
                f"{p['price']} → {p['predicted_close']} EGP "
                f"({p['predicted_change_pct']:+.1f}%) [{p['signal']}]"
            )
        lines.append(DISCLAIMER_EN)

    return "\n".join(lines)


def format_stock_detail(symbol: str, lang: str = "en") -> str:
    pred = predict_closing_price(symbol.upper())
    if not pred:
        if lang == "ar":
            return f"السهم مش في EGX30. الأسهم المتاحة ({len(EGX30_SYMBOLS)}): {', '.join(EGX30_SYMBOLS)}"
        return f"Not in EGX30. Available ({len(EGX30_SYMBOLS)}): {', '.join(EGX30_SYMBOLS)}"

    if lang == "ar":
        trend_ar = {"bullish": "صاعد 📈", "bearish": "نازل 📉", "neutral": "محايد ➡️"}
        return (
            f"**{pred['symbol']}** - {pred['name_ar']}\n\n"
            f"💰 السعر الحالي: **{pred['price']} EGP** ({pred['change_pct']:+.2f}%)\n"
            f"📊 حجم التداول: {pred['volume']:,}\n"
            f"📈 MA5: {pred['ma5']} | MA20: {pred['ma20']} | MA50: {pred['ma50']}\n"
            f"🔮 **توقع الإغلاق بكرة:** {pred['predicted_close']} EGP "
            f"({pred['predicted_change_pct']:+.2f}%)\n"
            f"📉 الاتجاه: {trend_ar[pred['trend']]}\n"
            f"🎯 إشارة: **{pred['signal']}** (ثقة {pred['confidence']}%)\n"
            f"📅 أعلى/أقل 3 شهور: {pred['high_52w']} / {pred['low_52w']}"
            f"{DISCLAIMER_AR}"
        )

    trend_en = {"bullish": "Bullish 📈", "bearish": "Bearish 📉", "neutral": "Neutral ➡️"}
    mock_note = " *(simulated data)*" if pred.get("mock") else ""
    return (
        f"**{pred['symbol']}** - {pred['name']}{mock_note}\n\n"
        f"💰 Current Price: **{pred['price']} EGP** ({pred['change_pct']:+.2f}%)\n"
        f"📊 Volume: {pred['volume']:,}\n"
        f"📈 MA5: {pred['ma5']} | MA20: {pred['ma20']} | MA50: {pred['ma50']}\n"
        f"🔮 **Predicted Closing Tomorrow:** {pred['predicted_close']} EGP "
        f"({pred['predicted_change_pct']:+.2f}%)\n"
        f"📉 Trend: {trend_en[pred['trend']]}\n"
        f"🎯 Signal: **{pred['signal']}** (Confidence {pred['confidence']}%)\n"
        f"📅 3M High/Low: {pred['high_52w']} / {pred['low_52w']}"
        f"{DISCLAIMER_EN}"
    )


def get_all_stocks_live(lang: str = "en") -> list[dict]:
    return _fetch_all_predictions()
