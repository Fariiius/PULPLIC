"""Cash Compass bilingual financial advisor chatbot."""

import re
from typing import Any

from . import bank_service, stock_service

ARABIC_PATTERN = re.compile(r"[\u0600-\u06FF\u0750-\u077F]")

GREETINGS = {
    "en": (
        "Hello! I'm **Cash Compass** 🧭 — your professional financial advisor for Egypt.\n\n"
        "I can help you with:\n"
        "• 🏦 All 36 Egyptian banks & opening accounts\n"
        "• 💳 Credit & debit cards\n"
        "• 💰 Loans & CDs interest rates\n"
        "• 📈 Live EGX30 stock prices & predictions (all 30 stocks)\n"
        "• 🎯 Personalized recommendations\n\n"
        "Ask me anything in **English** or **Egyptian Arabic**!"
    ),
    "ar": (
        "أهلاً! أنا **Cash Compass** 🧭 — مستشارك المالي المحترف في مصر.\n\n"
        "أقدر أساعدك في:\n"
        "• 🏦 كل الـ36 بنك مصري وفتح الحسابات\n"
        "• 💳 كروت Credit و Debit\n"
        "• 💰 القروض وشهادات الادخار والفوايد\n"
        "• 📈 أسعار EGX30 live والتوقعات (كل الـ30 سهم)\n"
        "• 🎯 توصيات مخصصة ليك\n\n"
        "اسألني أي حاجة **بالإنجليزي** أو **بالمصري**!"
    ),
}


def detect_language(text: str) -> str:
    arabic_chars = len(ARABIC_PATTERN.findall(text))
    return "ar" if arabic_chars > len(text) * 0.2 else "en"


def _matches(text: str, keywords: list[str]) -> bool:
    t = text.lower()
    return any(k in t for k in keywords)


def process_message(message: str, lang: str | None = None) -> dict[str, Any]:
    lang = lang or detect_language(message)
    text = message.strip()
    lower = text.lower()

    # Greetings
    if _matches(lower, ["hello", "hi", "hey", "start", "مرحب", "السلام", "اهلا", "أهلا", "ازيك", "إزيك"]):
        return {"reply": GREETINGS[lang], "lang": lang, "intent": "greeting"}

    # Banks
    if _matches(lower, ["bank", "banks", "بنك", "بنوك", "فتح حساب", "open account", "حساب"]):
        return {"reply": bank_service.format_banks_summary(lang), "lang": lang, "intent": "banks"}

    # Credit cards
    if _matches(lower, ["credit card", "credit", "كريديت", "ائتمان", "كارت", "credit cards"]):
        if _matches(lower, ["debit", "مدين", "فرق", "difference", "vs", "ولا"]):
            return {
                "reply": bank_service.get_debit_vs_credit(lang),
                "lang": lang,
                "intent": "debit_vs_credit",
            }
        return {"reply": bank_service.format_credit_cards(lang), "lang": lang, "intent": "credit_cards"}

    # Debit vs credit
    if _matches(lower, ["debit", "مدين", "debit or credit", "credit or debit"]):
        return {
            "reply": bank_service.get_debit_vs_credit(lang),
            "lang": lang,
            "intent": "debit_vs_credit",
        }

    # Loans
    if _matches(lower, ["loan", "loans", "قرض", "قروض", "تمويل", "mortgage", "عقاري", "car loan", "سيارة"]):
        loan_type = "personal"
        if _matches(lower, ["car", "auto", "سيارة", "عربية"]):
            loan_type = "auto"
        elif _matches(lower, ["mortgage", "home", "عقاري", "شقة", "بيت"]):
            loan_type = "mortgage"
        return {
            "reply": bank_service.format_loans(lang, loan_type),
            "lang": lang,
            "intent": "loans",
        }

    # CDs / savings
    if _matches(lower, ["cd", "cds", "deposit", "certificate", "وديع", "شهاد", "ادخار", "saving"]):
        return {"reply": bank_service.format_cds(lang), "lang": lang, "intent": "cds"}

    # Stock market overview
    if _matches(lower, [
        "stock", "stocks", "market", "egx", "bourse", "بورص", "سهم", "أسهم",
        "تداول", "predict", "prediction", "توقع", "بكرة", "tomorrow", "buy", "sell",
        "live", "live price", "اسعار",
    ]):
        # Specific stock symbol
        for symbol in stock_service.EGX_STOCKS:
            if symbol.lower() in lower or stock_service.EGX_STOCKS[symbol]["name"].lower() in lower:
                return {
                    "reply": stock_service.format_stock_detail(symbol, lang),
                    "lang": lang,
                    "intent": "stock_detail",
                }
        return {
            "reply": stock_service.get_market_overview(lang),
            "lang": lang,
            "intent": "market_overview",
        }

    # Recommendations
    if _matches(lower, ["recommend", "best", "advice", "suggest", "توص", "أفضل", "احسن", "أحسن", "نصيح"]):
        income = _extract_number(lower)
        goal = lower
        is_islamic = _matches(lower, ["islamic", "sharia", "إسلام", "اسلام", "حلال"])
        profile = {"income": income or 5000, "goal": goal, "islamic": is_islamic}
        return {
            "reply": bank_service.recommend_product(profile, lang),
            "lang": lang,
            "intent": "recommendation",
        }

    # Interest rates general
    if _matches(lower, ["interest", "rate", "rates", "فايد", "فائد", "نسب"]):
        if lang == "ar":
            reply = (
                "**أسعار الفايدة في مصر (2025-2026):**\n\n"
                "• 🏦 **شهادات ادخار:** 18% - 24% سنوياً\n"
                "• 💰 **حسابات توفير:** 12% - 17%\n"
                "• 💳 **كروت Credit:** ~2.2-2.5% شهرياً (~27-30% سنوياً)\n"
                "• 🏠 **قروض شخصية:** 17% - 25% سنوياً\n"
                "• 🚗 **قروض سيارات:** 15% - 22%\n"
                "• 🏡 **تمويل عقاري:** 14% - 19%\n\n"
                "عايز تفاصيل أكتر عن حاجة معينة؟"
            )
        else:
            reply = (
                "**Interest Rates in Egypt (2025-2026):**\n\n"
                "• 🏦 **CDs / Time Deposits:** 18% - 24% APR\n"
                "• 💰 **Savings Accounts:** 12% - 17% APR\n"
                "• 💳 **Credit Cards:** ~2.2-2.5% monthly (~27-30% APR)\n"
                "• 🏠 **Personal Loans:** 17% - 25% APR\n"
                "• 🚗 **Auto Loans:** 15% - 22% APR\n"
                "• 🏡 **Mortgages:** 14% - 19% APR\n\n"
                "Want details on any specific product?"
            )
        return {"reply": reply, "lang": lang, "intent": "interest_rates"}

    # Help
    if _matches(lower, ["help", "مساعد", "ايه", "إيه", "what can"]):
        return {"reply": GREETINGS[lang], "lang": lang, "intent": "help"}

    # Default fallback
    if lang == "ar":
        reply = (
            "مش فاهم سؤالك بالظبط، بس أنا هنا أساعدك! 😊\n\n"
            "جرب تسأل عن:\n"
            "• \"إزاي أفتح حساب بنكي؟\"\n"
            "• \"أحسن كريديت كارد؟\"\n"
            "• \"فوايد شهادات الادخار\"\n"
            "• \"أسعار البورصة النهاردة\"\n"
            "• \"أخد قرض ولا لا؟\""
        )
    else:
        reply = (
            "I'm not sure I understood that, but I'm here to help! 😊\n\n"
            "Try asking about:\n"
            "• \"How do I open a bank account?\"\n"
            "• \"Best credit card in Egypt?\"\n"
            "• \"CD interest rates\"\n"
            "• \"EGX stock prices today\"\n"
            "• \"Should I get a loan?\""
        )
    return {"reply": reply, "lang": lang, "intent": "fallback"}


def _extract_number(text: str) -> int | None:
    numbers = re.findall(r"\d+", text.replace(",", ""))
    if numbers:
        return int(numbers[0])
    return None
