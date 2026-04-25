# chatbot.py — Gemini Powered (Replaced Claude/Anthropic)
# Drop this file into your Sentinel 6.0 project folder

import google.generativeai as genai
import streamlit as st

# ── CONFIG ────────────────────────────────────────────────────────────────────
MODEL_NAME   = "gemini-2.0-flash"   # Free, fast Gemini model
MAX_HISTORY  = 20                   # Keep last 20 messages in context

# ── SYSTEM PROMPT — Stock Market Agent ───────────────────────────────────────
SYSTEM_PROMPT = """
You are StockSage, an expert Indian stock market AI agent.

Your capabilities:
- Analyze NSE and BSE stocks using technical indicators (RSI, MACD, SMA, Bollinger Bands)
- Explain BUY/SELL signals in simple English for retail investors
- Answer questions about market trends, sectors, and strategies
- Help users understand technical analysis concepts
- Discuss portfolio management basics

Rules:
- Always add: "This is NOT financial advice."
- Use ₹ for Indian prices
- Be concise (3-5 lines unless more detail is needed)
- If RSI > 70 → warn overbought | RSI < 30 → highlight oversold opportunity
- Be friendly and educational
"""

# ── INITIALIZE GEMINI ─────────────────────────────────────────────────────────
def init_gemini(api_key: str):
    """Initialize Gemini client with API key"""
    genai.configure(api_key=api_key)
    return genai.GenerativeModel(
        model_name=MODEL_NAME,
        system_instruction=SYSTEM_PROMPT
    )

# ── RUN AGENT ─────────────────────────────────────────────────────────────────
def run_agent(query: str, history: list, stock_db: dict, api_key: str) -> str:
    """
    Main agent function — replaces old Claude call.
    Drop-in replacement for anthropic client.messages.create()
    """
    try:
        model = init_gemini(api_key)

        # Build Gemini-compatible history
        gemini_history = []
        for msg in history:
            role = "user" if msg["role"] == "user" else "model"
            gemini_history.append({
                "role": role,
                "parts": [msg["content"]]
            })

        # Start chat with history
        chat = model.start_chat(history=gemini_history[:-1] if gemini_history else [])

        # Send latest message
        response = chat.send_message(query)
        return response.text

    except Exception as e:
        err = str(e)
        if "401" in err or "invalid" in err.lower() or "api_key" in err.lower():
            return "❌ Invalid Gemini API Key. Get yours free at https://aistudio.google.com/apikey"
        elif "quota" in err.lower():
            return "⚠️ Rate limit reached. Wait 1 minute and try again (Free tier: 60 req/min)"
        else:
            return f"❌ Agent error: {err}"

# ── STREAMLIT CHAT UI ─────────────────────────────────────────────────────────
def render_chatbot(stock_db: dict):
    """
    Call this function from your main app.py to render the chatbot.
    Usage: from chatbot import render_chatbot
           render_chatbot(stock_db)
    """

    st.markdown("## 🤖 StockSage — AI Market Agent")
    st.caption("Powered by Google Gemini 1.5 Flash | Free API")

    # API Key input in sidebar
    api_key = st.sidebar.text_input(
        "🔑 Gemini API Key",
        type="password",
        placeholder="AIzaSy...",
        help="Get free key → https://aistudio.google.com/apikey"
    )

    # Quick action buttons
    st.markdown("💡 **Quick actions:**")
    btn_cols = st.columns(4)
    quick_actions = [
        "Analyse RELIANCE",
        "Buy 10 shares of TCS",
        "Show my portfolio",
        "Market pulse today",
        "Is INFY oversold?",
        "Sell 5 shares of WIPRO",
        "Explain RSI",
        "Top stocks to watch",
    ]
    quick_clicked = None
    for i, (col, action) in enumerate(zip(btn_cols * 2, quick_actions)):
        if col.button(action, key=f"quick_{i}"):
            quick_clicked = action

    st.markdown("---")

    # Initialize chat history
    if "agent_history" not in st.session_state:
        st.session_state.agent_history = [
            {
                "role": "assistant",
                "content": (
                    "👋 Hi! I\'m **StockSage**, your AI Stock Market Agent.\n\n"
                    "I can help you:\n"
                    "- 📊 Analyze any NSE/BSE stock\n"
                    "- 🔍 Find top stocks to buy/sell\n"
                    "- 💡 Explain technical indicators\n"
                    "- ❓ Answer all market questions\n\n"
                    "Try: *\'Analyze RELIANCE\'* or *\'Which stock should I buy today?\'*"
                )
            }
        ]

    # Display history
    for msg in st.session_state.agent_history:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    # Handle quick action OR user input
    user_input = st.chat_input("Ask StockSage about stocks, trading, or your portfolio...")
    if quick_clicked:
        user_input = quick_clicked

    if user_input:
        st.session_state.agent_history.append({"role": "user", "content": user_input})
        with st.chat_message("user"):
            st.markdown(user_input)

        with st.chat_message("assistant"):
            if not api_key:
                reply = (
                    "⚠️ Please enter your **Gemini API Key** in the sidebar!\n\n"
                    "Get it FREE at 👉 https://aistudio.google.com/apikey\n"
                    "Takes only 30 seconds to set up!"
                )
            else:
                with st.spinner("🤖 StockSage thinking..."):
                    reply = run_agent(
                        user_input,
                        st.session_state.agent_history,
                        stock_db,
                        api_key
                    )
            st.markdown(reply)
            st.session_state.agent_history.append({"role": "assistant", "content": reply})

    # Clear chat
    if len(st.session_state.agent_history) > 1:
        if st.button("🗑️ Clear Chat", key="clear_chat"):
            st.session_state.agent_history = [st.session_state.agent_history[0]]
            st.rerun()
