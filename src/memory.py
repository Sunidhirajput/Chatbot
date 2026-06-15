MAX_HISTORY_TURNS = 6

FOLLOW_UP_SIGNALS = (
    "it", "that", "this", "those", "they", "them",
    "elaborate", "explain more", "tell me more", "what about",
    "second", "first", "third", "above", "previous", "also",
    "and what", "how about", "can you expand",
)


def format_chat_history(
    chat_history: list[dict], max_turns: int = MAX_HISTORY_TURNS
) -> str:
    """Format recent chat history for inclusion in the RAG prompt."""
    if not chat_history:
        return ""

    recent = chat_history[-(max_turns * 2) :]
    lines = []
    for msg in recent:
        role = "User" if msg["role"] == "user" else "Assistant"
        lines.append(f"{role}: {msg['content']}")

    return "\n".join(lines)


def build_search_query(user_question: str, chat_history: list[dict]) -> str:
    """Expand follow-up questions with prior context for better retrieval."""
    if not chat_history:
        return user_question

    last_user_msg = None
    for msg in reversed(chat_history):
        if msg["role"] == "user":
            last_user_msg = msg["content"]
            break

    if not last_user_msg:
        return user_question

    lower = user_question.lower()
    is_follow_up = (
        any(signal in lower for signal in FOLLOW_UP_SIGNALS)
        or len(user_question.split()) < 8
    )

    if is_follow_up:
        return f"{last_user_msg}. {user_question}"

    return user_question
