import json
from pathlib import Path

DATA_DIR = Path(__file__).parent.parent / "data"


def _load(filename: str) -> dict:
    with open(DATA_DIR / filename, encoding="utf-8") as f:
        return json.load(f)


def get_all_banks() -> list:
    return _load("banks.json")["banks"]


def get_bank_by_id(bank_id: str) -> dict | None:
    for bank in get_all_banks():
        if bank["id"] == bank_id.lower():
            return bank
    return None


def search_banks(query: str) -> list:
    q = query.lower()
    results = []
    for bank in get_all_banks():
        if (
            q in bank["name_en"].lower()
            or q in bank["name_ar"]
            or q in bank["id"]
        ):
            results.append(bank)
    return results


def get_credit_cards() -> list:
    return _load("credit_cards.json")["credit_cards"]


def get_debit_vs_credit(lang: str = "en") -> str:
    data = _load("credit_cards.json")["debit_vs_credit"]
    return data.get(lang, data["en"])


def get_loans(loan_type: str = "personal") -> list:
    data = _load("loans.json")
    key = {
        "personal": "personal_loans",
        "auto": "auto_loans",
        "car": "auto_loans",
        "mortgage": "mortgage_loans",
        "home": "mortgage_loans",
    }.get(loan_type.lower(), "personal_loans")
    return data.get(key, [])


def get_cds() -> list:
    return _load("cds.json")["certificates_of_deposit"]


def get_savings_accounts() -> list:
    return _load("cds.json")["savings_accounts"]


def format_banks_summary(lang: str = "en") -> str:
    banks = get_all_banks()
    total = len(banks)

    categories = {
        "public": ("Public Banks", "البنوك الحكومية"),
        "commercial": ("Commercial Banks", "البنوك التجارية"),
        "islamic": ("Islamic Banks", "البنوك الإسلامية"),
        "specialist": ("Specialist Banks", "البنوك المتخصصة"),
    }

    grouped: dict[str, list] = {}
    for b in banks:
        cat = b.get("category", "commercial")
        grouped.setdefault(cat, []).append(b)

    if lang == "ar":
        lines = [f"**🏦 كل البنوك المرخصة في مصر ({total} بنك):**\n"]
        for cat_id, (en_label, ar_label) in categories.items():
            if cat_id not in grouped:
                continue
            lines.append(f"\n**{ar_label} ({len(grouped[cat_id])}):**")
            for b in grouped[cat_id]:
                lines.append(f"• **{b['name_ar']}** — 📞 {b['phone']} | 💰 min: {b['min_balance']}")
                lines.append(f"  {b['account_opening']['ar']}")
    else:
        lines = [f"**🏦 All CBE-Licensed Banks in Egypt ({total} banks):**\n"]
        for cat_id, (en_label, ar_label) in categories.items():
            if cat_id not in grouped:
                continue
            lines.append(f"\n**{en_label} ({len(grouped[cat_id])}):**")
            for b in grouped[cat_id]:
                lines.append(f"• **{b['name_en']}** — 📞 {b['phone']} | 💰 min: {b['min_balance']}")
                lines.append(f"  {b['account_opening']['en']}")

    return "\n".join(lines)


def format_credit_cards(lang: str = "en") -> str:
    cards = get_credit_cards()
    if lang == "ar":
        lines = ["**كروت الائتمان في مصر:**\n"]
        for c in cards:
            lines.append(f"• **{c['name_ar']}** ({c['bank']})")
            lines.append(f"  💳 فايدة: {c['interest_rate']}")
            lines.append(f"  💰 رسوم سنوية: {c['annual_fee']}")
            lines.append(f"  🎯 {c['best_for']['ar']}\n")
    else:
        lines = ["**Credit Cards in Egypt:**\n"]
        for c in cards:
            lines.append(f"• **{c['name_en']}** ({c['bank']})")
            lines.append(f"  💳 Interest: {c['interest_rate']}")
            lines.append(f"  💰 Annual fee: {c['annual_fee']}")
            lines.append(f"  🎯 {c['best_for']['en']}\n")
    return "\n".join(lines)


def format_loans(lang: str = "en", loan_type: str = "personal") -> str:
    loans = get_loans(loan_type)
    type_label = {"personal": ("Personal Loans", "القروض الشخصية"),
                    "auto": ("Auto Loans", "قروض السيارات"),
                    "mortgage": ("Mortgage Loans", "قروض التمويل العقاري")}.get(
        loan_type, ("Loans", "القروض")
    )
    if lang == "ar":
        lines = [f"**{type_label[1]}:**\n"]
        for l in loans:
            name = l.get("name_ar", l.get("bank", ""))
            lines.append(f"• **{name}** ({l['bank']})")
            lines.append(f"  📊 فايدة: {l['interest_rate']}")
            if "max_amount" in l:
                lines.append(f"  💵 حد أقصى: {l['max_amount']}")
            lines.append(f"  ⏱ مدة: {l.get('tenure', 'N/A')}\n")
    else:
        lines = [f"**{type_label[0]}:**\n"]
        for l in loans:
            name = l.get("name_en", l.get("bank", ""))
            lines.append(f"• **{name}** ({l['bank']})")
            lines.append(f"  📊 Rate: {l['interest_rate']}")
            if "max_amount" in l:
                lines.append(f"  💵 Max: {l['max_amount']}")
            lines.append(f"  ⏱ Tenure: {l.get('tenure', 'N/A')}\n")
    return "\n".join(lines)


def format_cds(lang: str = "en") -> str:
    cds = get_cds()
    if lang == "ar":
        lines = ["**شهادات الادخار والودائع (CDs):**\n"]
        for c in cds:
            lines.append(f"• **{c['name_ar']}** ({c['bank']})")
            lines.append(f"  📈 فايدة: {c['interest_rate']}")
            lines.append(f"  💰 حد أدنى: {c['min_amount']}")
            lines.append(f"  ⏱ مدد: {', '.join(c['tenure_options'])}\n")
    else:
        lines = ["**Certificates of Deposit (CDs):**\n"]
        for c in cds:
            lines.append(f"• **{c['name_en']}** ({c['bank']})")
            lines.append(f"  📈 Rate: {c['interest_rate']}")
            lines.append(f"  💰 Min: {c['min_amount']}")
            lines.append(f"  ⏱ Terms: {', '.join(c['tenure_options'])}\n")
    return "\n".join(lines)


def recommend_product(user_profile: dict, lang: str = "en") -> str:
    income = user_profile.get("income", 0)
    goal = user_profile.get("goal", "").lower()
    is_islamic = user_profile.get("islamic", False)

    if lang == "ar":
        if "قرض" in goal or "loan" in goal or "تمويل" in goal:
            if income >= 5000:
                return (
                    "**توصيتي:** CIB Express Loan - أقل فايدة (18-22%) "
                    "للدخل فوق 5000 جنيه. QNB لو محتاج مبلغ أكبر.\n\n"
                    "⚠️ قارن العروض من 3 بنوك قبل ما تقرر."
                )
            return (
                "**توصيتي:** Banque Misr Personal Loan - "
                "حد أدنى دخل 2500 جنيه. NBE كمان خيار كويس."
            )
        if "cd" in goal or "وديع" in goal or "شهاد" in goal or "ادخار" in goal:
            if is_islamic:
                return "**توصيتي:** ADIB Investment Deposit - تمويل إسلامي بنسبة ربح ~19-22%."
            return (
                "**توصيتي:** Banque Misr Savings Certificate - "
                "فايدة لحد 24% لمدة 5 سنين. CIB لو عندك 5000+ جنيه."
            )
        if "credit" in goal or "كريديت" in goal or "ائتمان" in goal:
            if income >= 15000:
                return "**توصيتي:** CIB Visa Platinum - مكافآت عالية للدخل المرتفع."
            if income >= 5000:
                return "**توصيتي:** CIB Mastercard Classic - كويس للمبتدئين."
            return "**توصيتي:** Banque Misr Youth Card - للدخل من 3000 جنيه."
        return (
            "**توصيتي:** افتح حساب NBE أو Banque Misr (حد أدنى 500 جنيه) "
            "مع كارت Debit للمصاريف اليومية."
        )
    else:
        if "loan" in goal or "finance" in goal:
            if income >= 5000:
                return (
                    "**Recommendation:** CIB Express Loan - lowest rates (18-22% APR) "
                    "for income above EGP 5,000. QNB for larger amounts.\n\n"
                    "⚠️ Compare offers from 3 banks before deciding."
                )
            return (
                "**Recommendation:** Banque Misr Personal Loan - "
                "minimum income EGP 2,500. NBE is also a solid option."
            )
        if "cd" in goal or "deposit" in goal or "saving" in goal:
            if is_islamic:
                return "**Recommendation:** ADIB Investment Deposit - Sharia-compliant ~19-22% profit rate."
            return (
                "**Recommendation:** Banque Misr Savings Certificate - "
                "up to 24% for 5-year term. CIB if you have EGP 5,000+."
            )
        if "credit" in goal or "card" in goal:
            if income >= 15000:
                return "**Recommendation:** CIB Visa Platinum - high rewards for high income."
            if income >= 5000:
                return "**Recommendation:** CIB Mastercard Classic - great for first-time users."
            return "**Recommendation:** Banque Misr Youth Card - for income from EGP 3,000."
        return (
            "**Recommendation:** Open an NBE or Banque Misr account (min EGP 500) "
            "with a debit card for daily expenses."
        )
