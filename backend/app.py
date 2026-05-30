"""Cash Compass API server."""

import os
import socket
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel

from services import chatbot, stock_service

app = FastAPI(title="Cash Compass", description="Egyptian Financial Advisor Chatbot")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

FRONTEND_DIR = Path(__file__).parent.parent / "frontend"


class ChatRequest(BaseModel):
    message: str
    lang: str | None = None


class ChatResponse(BaseModel):
    reply: str
    lang: str
    intent: str


@app.post("/api/chat", response_model=ChatResponse)
async def chat(req: ChatRequest):
    result = chatbot.process_message(req.message, req.lang)
    return ChatResponse(**result)


@app.get("/api/stocks")
async def get_stocks(lang: str = "en"):
    return {"stocks": stock_service.get_all_stocks_live(lang)}


@app.get("/api/stocks/{symbol}")
async def get_stock(symbol: str, lang: str = "en"):
    detail = stock_service.predict_closing_price(symbol.upper())
    if not detail:
        return {"error": "Stock not found"}
    return detail


@app.get("/api/market")
async def market_overview(lang: str = "en"):
    return {"overview": stock_service.get_market_overview(lang)}


@app.get("/api/network")
async def network_info():
    ips = set()
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.connect(("8.8.8.8", 80))
            ips.add(s.getsockname()[0])
    except OSError:
        pass
    return {"port": int(os.environ.get("PORT", 8000)), "ips": sorted(ips)}


@app.get("/api/health")
async def health():
    return {"status": "ok", "app": "Cash Compass"}


@app.get("/")
async def root():
    return FileResponse(FRONTEND_DIR / "index.html")


app.mount("/assets", StaticFiles(directory=FRONTEND_DIR / "assets"), name="assets")
app.mount("/css", StaticFiles(directory=FRONTEND_DIR / "css"), name="css")
app.mount("/js", StaticFiles(directory=FRONTEND_DIR / "js"), name="js")


@app.get("/manifest.json")
async def manifest():
    return FileResponse(FRONTEND_DIR / "manifest.json")


@app.get("/sw.js")
async def service_worker():
    return FileResponse(FRONTEND_DIR / "sw.js", media_type="application/javascript")
