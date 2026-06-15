import os

import streamlit as st
from src.document_manager import DEFAULT_DOC_ID, ingest_pdf_file
from src.llm_chain import RAGChatbotEngine

st.set_page_config(
    page_title="Power BI Copilot",
    page_icon="📊",
    layout="centered",
    initial_sidebar_state="collapsed",
)

CUSTOM_CSS = """
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }

    .stApp {
        background-color: #0a0c10 !important;
        background-image:
            radial-gradient(ellipse 80% 50% at 50% -10%, rgba(242, 201, 76, 0.12) 0%, transparent 60%),
            linear-gradient(rgba(255,255,255,0.02) 1px, transparent 1px),
            linear-gradient(90deg, rgba(255,255,255,0.02) 1px, transparent 1px) !important;
        background-size: 100% 100%, 48px 48px, 48px 48px !important;
        color: #e8eaed !important;
    }

    .main .block-container {
        max-width: 820px;
        padding-top: 2rem;
        padding-bottom: 6rem;
    }

    section[data-testid="stBottom"],
    section[data-testid="stBottom"] > div,
    section[data-testid="stBottom"] .block-container {
        background-color: #0a0c10 !important;
    }

    #MainMenu, footer, header[data-testid="stHeader"] {
        visibility: hidden;
    }

    /* ── Hero ── */
    @keyframes fadeInUp {
        from { opacity: 0; transform: translateY(24px); }
        to   { opacity: 1; transform: translateY(0); }
    }

    @keyframes pulseGlow {
        0%, 100% { opacity: 0.35; transform: scale(1); }
        50%       { opacity: 0.65; transform: scale(1.08); }
    }

    @keyframes floatIcon {
        0%, 100% { transform: translateY(0); }
        50%       { transform: translateY(-4px); }
    }

    .hero {
        text-align: center;
        padding: 1rem 1rem 2rem;
        animation: fadeInUp 0.7s ease-out both;
    }

    .logo-wrap {
        position: relative;
        display: inline-block;
        margin-bottom: 1.25rem;
    }

    .logo-glow {
        position: absolute;
        inset: -18px;
        border-radius: 50%;
        background: radial-gradient(circle, rgba(242,201,76,0.35) 0%, transparent 70%);
        animation: pulseGlow 3s ease-in-out infinite;
    }

    .logo-icon {
        position: relative;
        width: 56px;
        height: 56px;
        background: #F2C94C;
        border-radius: 14px 14px 14px 4px;
        display: flex;
        align-items: center;
        justify-content: center;
        margin: 0 auto;
        animation: floatIcon 3s ease-in-out infinite;
        box-shadow: 0 8px 32px rgba(242, 201, 76, 0.3);
    }

    .hero h1 {
        font-size: 2.4rem;
        font-weight: 700;
        color: #ffffff;
        margin: 0 0 0.75rem;
        letter-spacing: -0.03em;
        line-height: 1.2;
    }

    .hero h1 span {
        color: #F2C94C;
    }

    .hero p {
        color: #9ca3af;
        font-size: 1rem;
        max-width: 520px;
        margin: 0 auto;
        line-height: 1.6;
    }

    /* ── Suggestion cards ── */
    .suggestion-grid {
        display: grid;
        grid-template-columns: 1fr 1fr;
        gap: 0.75rem;
        margin: 0 0 1.5rem;
    }

    @media (max-width: 600px) {
        .suggestion-grid { grid-template-columns: 1fr; }
        .hero h1 { font-size: 1.75rem; }
    }

    .suggestion-grid div[data-testid="stButton"] {
        animation: fadeInUp 0.6s ease-out both;
    }

    .suggestion-grid div[data-testid="stButton"]:nth-child(1) { animation-delay: 0.15s; }
    .suggestion-grid div[data-testid="stButton"]:nth-child(2) { animation-delay: 0.25s; }
    .suggestion-grid div[data-testid="stButton"]:nth-child(3) { animation-delay: 0.35s; }
    .suggestion-grid div[data-testid="stButton"]:nth-child(4) { animation-delay: 0.45s; }

    .suggestion-grid button {
        background: #151820 !important;
        border: 1px solid #2a2f3d !important;
        border-radius: 12px !important;
        padding: 1rem 1.1rem !important;
        height: auto !important;
        min-height: 88px !important;
        text-align: left !important;
        white-space: pre-wrap !important;
        color: #ffffff !important;
        font-size: 0.88rem !important;
        line-height: 1.45 !important;
        transition: all 0.25s cubic-bezier(0.4, 0, 0.2, 1) !important;
        box-shadow: 0 2px 8px rgba(0,0,0,0.2) !important;
    }

    .suggestion-grid button:hover {
        background: #1c2230 !important;
        border-color: #F2C94C !important;
        transform: translateY(-3px) scale(1.02) !important;
        box-shadow: 0 8px 24px rgba(242, 201, 76, 0.15) !important;
    }

    .suggestion-grid button:active {
        transform: translateY(0) scale(0.99) !important;
    }

    .suggestion-grid button p {
        color: #ffffff !important;
    }

    /* ── Chat messages ── */
    .chat-section {
        animation: fadeInUp 0.5s ease-out both;
    }

    div[data-testid="stChatMessage"] {
        background: #151820 !important;
        border: 1px solid #2a2f3d !important;
        border-radius: 14px !important;
        padding: 0.5rem 0.75rem !important;
        margin-bottom: 0.75rem !important;
        animation: fadeInUp 0.4s ease-out both;
        transition: border-color 0.2s ease;
    }

    div[data-testid="stChatMessage"]:hover {
        border-color: #3d4455 !important;
    }

    div[data-testid="stChatMessage"] p,
    div[data-testid="stChatMessage"] li,
    div[data-testid="stChatMessage"] span,
    div[data-testid="stChatMessage"] strong,
    div[data-testid="stChatMessage"] em,
    div[data-testid="stChatMessage"] h1,
    div[data-testid="stChatMessage"] h2,
    div[data-testid="stChatMessage"] h3,
    div[data-testid="stChatMessage"] h4,
    div[data-testid="stChatMessage"] .stMarkdown,
    div[data-testid="stChatMessage"] [data-testid="stMarkdownContainer"] {
        color: #e8eaed !important;
    }

    div[data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-user"]) {
        background: #1a2030 !important;
        border-color: rgba(242, 201, 76, 0.25) !important;
    }

    .unknown-msg {
        color: #fcd34d !important;
        background: rgba(242, 201, 76, 0.08);
        border-left: 3px solid #F2C94C;
        padding: 0.75rem 1rem;
        border-radius: 0 10px 10px 0;
        font-size: 0.92rem;
        line-height: 1.55;
    }

    /* ── Clear chat ── */
    .clear-wrap div[data-testid="stButton"] button {
        background: transparent !important;
        border: 1px solid #2a2f3d !important;
        color: #9ca3af !important;
        font-size: 0.8rem !important;
        padding: 0.3rem 0.9rem !important;
        border-radius: 8px !important;
        transition: all 0.2s ease !important;
    }

    .clear-wrap div[data-testid="stButton"] button:hover {
        border-color: #F2C94C !important;
        color: #F2C94C !important;
        background: rgba(242,201,76,0.06) !important;
    }

    /* ── Chat input ── */
    .input-hint {
        color: #6b7280;
        font-size: 0.78rem;
        margin: 0 0 0.5rem 0.25rem;
        animation: fadeInUp 0.6s ease-out 0.5s both;
    }

    .input-hint kbd {
        background: #1c2230;
        border: 1px solid #2a2f3d;
        border-radius: 4px;
        padding: 1px 6px;
        font-size: 0.72rem;
        color: #9ca3af;
    }

    div[data-testid="stChatInput"] {
        background: transparent !important;
        border: none !important;
        padding: 0 !important;
        animation: fadeInUp 0.6s ease-out 0.4s both;
    }

    div[data-testid="stChatInput"] > div {
        background: #151820 !important;
        border: 2px solid #F2C94C !important;
        border-radius: 14px !important;
        transition: box-shadow 0.25s ease, border-color 0.25s ease !important;
    }

    div[data-testid="stChatInput"] > div:focus-within {
        box-shadow: 0 0 0 4px rgba(242, 201, 76, 0.15) !important;
    }

    div[data-testid="stChatInput"] textarea {
        background: transparent !important;
        color: #ffffff !important;
        border: none !important;
        font-size: 0.95rem !important;
    }

    div[data-testid="stChatInput"] textarea::placeholder {
        color: #6b7280 !important;
    }

    div[data-testid="stChatInput"] button {
        background: #F2C94C !important;
        color: #0a0c10 !important;
        border-radius: 50% !important;
        transition: transform 0.2s ease, box-shadow 0.2s ease !important;
    }

    div[data-testid="stChatInput"] button:hover {
        transform: scale(1.08) !important;
        box-shadow: 0 4px 16px rgba(242, 201, 76, 0.4) !important;
    }

    /* ── Footer ── */
    .footer-note {
        text-align: center;
        color: #4b5563;
        font-size: 0.78rem;
        margin-top: 1.25rem;
        animation: fadeInUp 0.6s ease-out 0.6s both;
    }

    /* ── Spinner ── */
    .stSpinner > div {
        border-top-color: #F2C94C !important;
    }
</style>
"""

st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

PDF_PATH = "data/Power BI User Guidelines.pdf"

SUGGESTIONS = [
    {
        "icon": "📋",
        "title": "Report formatting standards",
        "query": "What are the report formatting standards?",
        "desc": "Learn about layout, fonts, and visual rules…",
    },
    {
        "icon": "🧭",
        "title": "Navigate Power BI reports",
        "query": "How do I navigate Power BI reports?",
        "desc": "Understand menus, filters, and drill-downs…",
    },
    {
        "icon": "💱",
        "title": "Currency formatting rules",
        "query": "What are the currency formatting standards?",
        "desc": "Rupee symbols, grouping, and precision…",
    },
    {
        "icon": "📤",
        "title": "Data export limitations",
        "query": "What are the data export limitations?",
        "desc": "Know what you can and cannot export…",
    },
]


def init_session_state():
    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []


def ensure_vector_store() -> bool:
    if os.path.exists("vector_store"):
        return True
    if os.path.exists(PDF_PATH):
        with st.spinner("Loading Power BI guidelines…"):
            try:
                ingest_pdf_file(PDF_PATH, doc_id=DEFAULT_DOC_ID)
                return True
            except Exception as e:
                st.error(f"Failed to load document: {e}")
                return False
    return False


@st.cache_resource
def load_chatbot_engine():
    return RAGChatbotEngine()


def render_hero():
    st.markdown(
        """
        <div class="hero">
            <div class="logo-wrap">
                <div class="logo-glow"></div>
                <div class="logo-icon">
                    <svg width="28" height="28" viewBox="0 0 28 28" fill="none">
                        <rect x="4" y="14" width="5" height="10" rx="1" fill="#0a0c10"/>
                        <rect x="11" y="9"  width="5" height="15" rx="1" fill="#0a0c10"/>
                        <rect x="18" y="5"  width="5" height="19" rx="1" fill="#0a0c10"/>
                    </svg>
                </div>
            </div>
            <h1>Your <span>Power BI</span> copilot</h1>
            <p>Ask about report navigation, formatting standards, data export rules,
            or any topic covered in the Power BI User Guidelines.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_suggestions():
    if st.session_state.chat_history:
        return

    st.markdown('<div class="suggestion-grid">', unsafe_allow_html=True)
    cols = st.columns(2)
    for i, card in enumerate(SUGGESTIONS):
        with cols[i % 2]:
            label = f"{card['icon']}  {card['title']}\n{card['desc']}"
            if st.button(label, key=f"suggest_{i}", use_container_width=True):
                st.session_state.pending_query = card["query"]
    st.markdown("</div>", unsafe_allow_html=True)


def render_chat():
    if not st.session_state.chat_history:
        return

    st.markdown('<div class="chat-section">', unsafe_allow_html=True)
    for message in st.session_state.chat_history:
        with st.chat_message(message["role"]):
            if message.get("in_scope") is False:
                st.markdown(
                    f'<div class="unknown-msg">{message["content"]}</div>',
                    unsafe_allow_html=True,
                )
            else:
                st.markdown(message["content"])
    st.markdown("</div>", unsafe_allow_html=True)


def process_query(user_query: str, bot_engine: RAGChatbotEngine):
    st.session_state.chat_history.append({"role": "user", "content": user_query})

    with st.spinner("Thinking…"):
        response = bot_engine.get_response(
            user_query,
            chat_history=st.session_state.chat_history[:-1],
            doc_id=DEFAULT_DOC_ID,
        )

    st.session_state.chat_history.append(
        {
            "role": "assistant",
            "content": response.answer,
            "in_scope": response.in_scope,
        }
    )


def main():
    init_session_state()

    if not ensure_vector_store():
        st.error("Document not found. Please run `python src/ingestion.py` first.")
        st.stop()

    bot_engine = load_chatbot_engine()

    render_hero()

    if st.session_state.chat_history:
        st.markdown('<div class="clear-wrap">', unsafe_allow_html=True)
        col1, col2 = st.columns([5, 1])
        with col2:
            if st.button("Clear chat"):
                st.session_state.chat_history = []
                st.rerun()
        st.markdown("</div>", unsafe_allow_html=True)

    render_suggestions()
    render_chat()

    pending = st.session_state.pop("pending_query", None)
    if pending:
        process_query(pending, bot_engine)
        st.rerun()

    st.markdown(
        '<p class="input-hint">Press <kbd>Enter</kbd> to send &nbsp;·&nbsp; '
        "<kbd>Shift</kbd> + <kbd>Enter</kbd> for new line</p>",
        unsafe_allow_html=True,
    )

    if user_query := st.chat_input(
        "Ask anything about Power BI guidelines, formatting, or navigation…"
    ):
        process_query(user_query, bot_engine)
        st.rerun()

    st.markdown(
        '<p class="footer-note">'
        "Answers are based on the Power BI User Guidelines — "
        "verify important details before applying."
        "</p>",
        unsafe_allow_html=True,
    )


if __name__ == "__main__":
    main()
