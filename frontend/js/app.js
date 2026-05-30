const I18N = {
  en: {
    nav_chat: "Chat Advisor",
    nav_stocks: "Live Stocks",
    nav_banks: "Banks & Rates",
    disclaimer: "Not financial advice. Always verify with your bank.",
    chat_title: "Ask Cash Compass",
    chat_subtitle: "Your AI financial advisor for Egypt — banks, loans, cards & stocks",
    online: "Online",
    qa_cards: "Credit Cards",
    qa_cds: "CD Rates",
    qa_stocks: "Stock Market",
    qa_banks: "Open Account",
    qa_debit: "Debit vs Credit",
    qa_loans: "Loans",
    input_placeholder: "Ask about banks, loans, cards, or stocks...",
    stocks_title: "EGX30 Live Market",
    stocks_subtitle: "All 30 EGX30 stocks — live prices & predictions",
    refresh: "Refresh",
    banks_title: "Egyptian Banking",
    banks_subtitle: "All 36 CBE-licensed banks — compare rates",
    tab_banks: "Banks",
    tab_cards: "Credit Cards",
    tab_loans: "Loans",
    tab_cds: "CDs & Savings",
    loading: "Loading...",
    welcome: "Hello! I'm **Cash Compass** 🧭 — your professional financial advisor for Egypt.\n\nI can help you with:\n• 🏦 All 36 Egyptian banks & opening accounts\n• 💳 Credit & debit cards\n• 💰 Loans & CDs interest rates\n• 📈 Live EGX30 prices & predictions (all 30 stocks)\n• 🎯 Personalized recommendations\n\nAsk me anything in **English** or **Egyptian Arabic**!",
    pred_tomorrow: "Predicted tomorrow",
    volume: "Volume",
    annual_fee: "Annual Fee",
    interest: "Interest",
    min_income: "Min Income",
    max_amount: "Max Amount",
    tenure: "Tenure",
    min_amount: "Min Amount",
    phone: "Phone",
    branches: "Branches",
    min_balance: "Min Balance",
    qa_prompts: {
      cards: "What are the best credit cards in Egypt?",
      cds: "Show me CD interest rates",
      stocks: "EGX stock market overview",
      banks: "How do I open a bank account?",
      debit: "Debit vs credit card which is better?",
      loans: "Recommend best loan for me",
    },
  },
  ar: {
    nav_chat: "المستشار",
    nav_stocks: "البورصة Live",
    nav_banks: "البنوك والفوايد",
    disclaimer: "مش نصيحة استثمارية. تأكد من البنك.",
    chat_title: "اسأل Cash Compass",
    chat_subtitle: "مستشارك المالي في مصر — بنوك، قروض، كروت وأسهم",
    online: "متصل",
    qa_cards: "كروت Credit",
    qa_cds: "فوايد الشهادات",
    qa_stocks: "البورصة",
    qa_banks: "فتح حساب",
    qa_debit: "Debit vs Credit",
    qa_loans: "قروض",
    input_placeholder: "اسأل عن البنوك، القروض، الكروت، أو الأسهم...",
    stocks_title: "EGX30 Live",
    stocks_subtitle: "كل الـ30 سهم — أسعار live وتوقعات",
    refresh: "تحديث",
    banks_title: "البنوك المصرية",
    banks_subtitle: "كل الـ36 بنك مرخص من البنك المركزي",
    tab_banks: "البنوك",
    tab_cards: "كروت Credit",
    tab_loans: "قروض",
    tab_cds: "شهادات وادخار",
    loading: "جاري التحميل...",
    welcome: "أهلاً! أنا **Cash Compass** 🧭 — مستشارك المالي المحترف في مصر.\n\nأقدر أساعدك في:\n• 🏦 كل الـ36 بنك مصري وفتح الحسابات\n• 💳 كروت Credit و Debit\n• 💰 القروض وشهادات الادخار والفوايد\n• 📈 أسعار EGX30 live (كل الـ30 سهم)\n• 🎯 توصيات مخصصة ليك\n\nاسألني أي حاجة **بالإنجليزي** أو **بالمصري**!",
    pred_tomorrow: "توقع بكرة",
    volume: "حجم التداول",
    annual_fee: "رسوم سنوية",
    interest: "فايدة",
    min_income: "حد أدنى للدخل",
    max_amount: "حد أقصى",
    tenure: "المدة",
    min_amount: "حد أدنى",
    phone: "تليفون",
    branches: "فروع",
    min_balance: "حد أدنى للرصيد",
    qa_prompts: {
      cards: "إيه أحسن كريديت كارد في مصر؟",
      cds: "فوايد شهادات الادخار",
      stocks: "نظرة على البورصة المصرية",
      banks: "إزاي أفتح حساب بنكي؟",
      debit: "Debit ولا Credit أحسن؟",
      loans: "ترشحلي أحسن قرض",
    },
  },
};

let currentLang = "en";

const chatMessages = document.getElementById("chat-messages");
const chatInput = document.getElementById("chat-input");
const sendBtn = document.getElementById("send-btn");
const welcomeMsg = document.getElementById("welcome-msg");

function t(key) {
  return I18N[currentLang][key] || key;
}

function applyI18n() {
  document.querySelectorAll("[data-i18n]").forEach((el) => {
    el.textContent = t(el.dataset.i18n);
  });
  document.querySelectorAll("[data-i18n-placeholder]").forEach((el) => {
    el.placeholder = t(el.dataset.i18nPlaceholder);
  });
  document.body.dir = currentLang === "ar" ? "rtl" : "ltr";
  welcomeMsg.innerHTML = formatMarkdown(t("welcome"));

  const qaKeys = ["cards", "cds", "stocks", "banks", "debit", "loans"];
  document.querySelectorAll(".quick-btn").forEach((btn, i) => {
    if (qaKeys[i]) btn.dataset.prompt = I18N[currentLang].qa_prompts[qaKeys[i]];
  });
}

function formatMarkdown(text) {
  return text
    .replace(/\*\*(.*?)\*\*/g, "<strong>$1</strong>")
    .replace(/\*(.*?)\*/g, "<em>$1</em>")
    .replace(/\n/g, "<br>");
}

function addMessage(content, isUser = false) {
  const div = document.createElement("div");
  div.className = `message ${isUser ? "user" : "bot"}`;

  if (!isUser) {
    const avatar = document.createElement("img");
    avatar.src = "/assets/logo.png";
    avatar.alt = "";
    avatar.className = "msg-avatar";
    div.appendChild(avatar);
  }

  const bubble = document.createElement("div");
  bubble.className = "msg-bubble";
  bubble.innerHTML = isUser ? content : formatMarkdown(content);
  div.appendChild(bubble);

  chatMessages.appendChild(div);
  chatMessages.scrollTop = chatMessages.scrollHeight;
  return bubble;
}

function showTyping() {
  const bubble = addMessage("");
  bubble.classList.add("typing");
  bubble.textContent = "";
  return bubble;
}

async function sendMessage(text) {
  if (!text.trim()) return;

  addMessage(text, true);
  chatInput.value = "";
  chatInput.style.height = "auto";
  sendBtn.disabled = true;

  const typing = showTyping();

  try {
    const res = await fetch("/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message: text, lang: currentLang }),
    });
    const data = await res.json();
    typing.parentElement.remove();
    addMessage(data.reply);
  } catch {
    typing.parentElement.remove();
    addMessage(currentLang === "ar" ? "حصل خطأ. جرب تاني." : "Something went wrong. Please try again.");
  }

  sendBtn.disabled = false;
}

sendBtn.addEventListener("click", () => sendMessage(chatInput.value));
chatInput.addEventListener("keydown", (e) => {
  if (e.key === "Enter" && !e.shiftKey) {
    e.preventDefault();
    sendMessage(chatInput.value);
  }
});
chatInput.addEventListener("input", () => {
  chatInput.style.height = "auto";
  chatInput.style.height = Math.min(chatInput.scrollHeight, 120) + "px";
});

document.querySelectorAll(".quick-btn").forEach((btn) => {
  btn.addEventListener("click", () => sendMessage(btn.dataset.prompt));
});

// Navigation
document.querySelectorAll(".nav-btn").forEach((btn) => {
  btn.addEventListener("click", () => {
    document.querySelectorAll(".nav-btn").forEach((b) => b.classList.remove("active"));
    document.querySelectorAll(".section").forEach((s) => s.classList.remove("active"));
    btn.classList.add("active");
    document.getElementById(`section-${btn.dataset.section}`).classList.add("active");

    if (btn.dataset.section === "stocks") loadStocks();
    if (btn.dataset.section === "banks") loadBanksTab("banks-list");
  });
});

// Language toggle
document.querySelectorAll(".lang-btn").forEach((btn) => {
  btn.addEventListener("click", () => {
    currentLang = btn.dataset.lang;
    document.querySelectorAll(".lang-btn").forEach((b) => {
      b.classList.toggle("active", b.dataset.lang === currentLang);
    });
    applyI18n();
  });
});

// Stocks
async function loadStocks() {
  const grid = document.getElementById("stocks-grid");
  grid.innerHTML = `<div class="loading-skeleton">${t("loading")}</div>`;

  try {
    const res = await fetch(`/api/stocks?lang=${currentLang}`);
    const data = await res.json();
    grid.innerHTML = "";

    data.stocks.forEach((stock) => {
      const changeClass = stock.change_pct >= 0 ? "positive" : "negative";
      const predClass = (stock.predicted_change_pct || 0) >= 0 ? "positive" : "negative";
      const name = currentLang === "ar" ? (stock.name_ar || stock.name) : stock.name;

      const card = document.createElement("div");
      card.className = "stock-card";
      card.innerHTML = `
        <div class="stock-header">
          <div>
            <div class="stock-symbol">${stock.symbol}</div>
            <div class="stock-name">${name}</div>
          </div>
          <span class="signal-badge signal-${stock.signal || "HOLD"}">${stock.signal || "HOLD"}</span>
        </div>
        <div class="stock-price">${stock.price} <small style="font-size:0.7rem;color:var(--text-muted)">EGP</small></div>
        <div class="stock-change ${changeClass}">${stock.change_pct >= 0 ? "+" : ""}${stock.change_pct}%</div>
        <div class="stock-prediction">
          ${t("pred_tomorrow")}: <strong class="${predClass}">${stock.predicted_close} EGP (${stock.predicted_change_pct >= 0 ? "+" : ""}${stock.predicted_change_pct || 0}%)</strong>
          <br>${t("volume")}: ${(stock.volume || 0).toLocaleString()}
        </div>
      `;
      card.addEventListener("click", () => {
        document.querySelector('[data-section="chat"]').click();
        sendMessage(`${stock.symbol} stock price and prediction`);
      });
      grid.appendChild(card);
    });
  } catch {
    grid.innerHTML = `<div class="loading-skeleton">${currentLang === "ar" ? "فشل التحميل" : "Failed to load"}</div>`;
  }
}

document.getElementById("refresh-stocks").addEventListener("click", loadStocks);

// Banks tabs
const BANKS_DATA = {
  "banks-list": async () => {
    const res = await fetch("/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        message: currentLang === "ar" ? "البنوك المصرية" : "Egyptian banks",
        lang: currentLang,
      }),
    });
    return (await res.json()).reply;
  },
  "cards-list": async () => {
    const res = await fetch("/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        message: currentLang === "ar" ? "كروت credit" : "credit cards",
        lang: currentLang,
      }),
    });
    return (await res.json()).reply;
  },
  "loans-list": async () => {
    const res = await fetch("/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        message: currentLang === "ar" ? "قروض" : "loans",
        lang: currentLang,
      }),
    });
    return (await res.json()).reply;
  },
  "cds-list": async () => {
    const res = await fetch("/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        message: currentLang === "ar" ? "شهادات ادخار" : "CD interest rates",
        lang: currentLang,
      }),
    });
    return (await res.json()).reply;
  },
};

async function loadBanksTab(tab) {
  const content = document.getElementById("banks-content");
  content.innerHTML = `<div class="loading-skeleton">${t("loading")}</div>`;

  document.querySelectorAll(".tab-btn").forEach((b) => {
    b.classList.toggle("active", b.dataset.tab === tab);
  });

  try {
    const reply = await BANKS_DATA[tab]();
    const items = reply.split("\n").filter((l) => l.startsWith("•"));

    if (items.length === 0) {
      content.innerHTML = `<div class="info-card">${formatMarkdown(reply)}</div>`;
      return;
    }

    content.innerHTML = "";
    let currentCard = null;

    reply.split("\n").forEach((line) => {
      if (line.startsWith("• **")) {
        if (currentCard) content.appendChild(currentCard);
        currentCard = document.createElement("div");
        currentCard.className = "info-card";
        const title = line.replace(/^• \*\*(.*?)\*\*(.*)/, "$1$2");
        currentCard.innerHTML = `<h3>${formatMarkdown(line.replace(/^• /, ""))}</h3>`;
      } else if (currentCard && line.trim()) {
        const row = document.createElement("div");
        row.className = "info-row";
        const parts = line.trim().replace(/^[\s📞💳💰🎯📊💵⏱📈🌐]+/, "").split(":");
        if (parts.length >= 2) {
          row.innerHTML = `<span>${parts[0].trim()}</span><span>${parts.slice(1).join(":").trim()}</span>`;
        } else {
          row.innerHTML = `<span>${formatMarkdown(line.trim())}</span>`;
        }
        currentCard.appendChild(row);
      }
    });
    if (currentCard) content.appendChild(currentCard);
  } catch {
    content.innerHTML = `<div class="loading-skeleton">${currentLang === "ar" ? "فشل التحميل" : "Failed to load"}</div>`;
  }
}

document.querySelectorAll(".tab-btn").forEach((btn) => {
  btn.addEventListener("click", () => loadBanksTab(btn.dataset.tab));
});

applyI18n();

if ("serviceWorker" in navigator) {
  navigator.serviceWorker.register("/sw.js").catch(() => {});
}
