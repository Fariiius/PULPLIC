# Cash Compass 🧭

**Cash Compass** is a bilingual (English + Egyptian Arabic) AI financial advisor web app for Egypt. It helps users navigate Egyptian banking, credit cards, loans, CDs, and the EGX stock market.

## Features

- **Bilingual Chatbot** — Ask in English or Egyptian Arabic (Masry)
- **Egyptian Banks** — NBE, CIB, Banque Misr, QNB, HSBC, ADIB, and more
- **Credit & Debit Cards** — Compare rates, fees, and get recommendations
- **Loans** — Personal, auto, and mortgage rates from all major banks
- **CDs & Savings** — Certificate of deposit interest rates comparison
- **Live EGX Stocks** — Real-time prices via Yahoo Finance (with fallback)
- **Stock Predictions** — Technical analysis-based closing price predictions
- **Modern UI** — Dark theme with mint green branding matching the logo

## Quick Start

### 1. Install dependencies

```bash
cd backend
pip install -r requirements.txt
```

### 2. Run the server

```bash
cd backend
uvicorn app:app --reload --host 0.0.0.0 --port 8000
```

### 3. Open in browser

Visit **http://localhost:8000**

## Example Questions

**English:**
- "What are the best credit cards in Egypt?"
- "Show me CD interest rates"
- "EGX stock market overview"
- "Should I get debit or credit card?"
- "COMI stock price and prediction"

**Arabic (Masry):**
- "إزاي أفتح حساب بنكي؟"
- "إيه أحسن كريديت كارد؟"
- "فوايد شهادات الادخار"
- "أسعار البورصة النهاردة"
- "Debit ولا Credit أحسن؟"

## Project Structure

```
Cash Compass/
├── backend/
│   ├── app.py              # FastAPI server
│   ├── requirements.txt
│   ├── data/               # Bank & product data
│   └── services/
│       ├── chatbot.py      # Intent detection & responses
│       ├── bank_service.py # Egyptian banking data
│       └── stock_service.py# EGX live prices & predictions
└── frontend/
    ├── index.html
    ├── css/style.css
    ├── js/app.js
    └── assets/logo.png
```

## Disclaimer

Cash Compass provides informational content only. Stock predictions use simple technical analysis and are **not financial advice**. Always verify rates directly with your bank before making financial decisions.
