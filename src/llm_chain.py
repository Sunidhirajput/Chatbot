from typing import Optional

from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma
from langchain_core.prompts import ChatPromptTemplate

from src.memory import build_search_query, format_chat_history

load_dotenv()

SIMILARITY_THRESHOLD = 1.1
RETRIEVAL_K = 4

SYSTEM_PROMPT = """You are a helpful assistant for the Power BI User Guidelines document.

RULES:
1. Answer ONLY using the Context below. Never use outside knowledge.
2. Write clear, professional answers using markdown when helpful.
3. For follow-up questions, use the Conversation History to understand context, then answer from the Context.
4. If the Context does not contain the answer, respond with EXACTLY:
"I apologize, but I could not find information about that in the Power BI User Guidelines. Please try asking a different question related to the document."

Conversation History:
{chat_history}

Context:
{context}
"""

OUT_OF_SCOPE_MESSAGE = (
    "I apologize, but I could not find information about that in the "
    "Power BI User Guidelines. Please try asking a different question "
    "related to the document."
)


class ChatResponse:
    def __init__(self, answer: str, in_scope: bool):
        self.answer = answer
        self.in_scope = in_scope


class RAGChatbotEngine:
    def __init__(self):
        self.embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
        self.vector_db = Chroma(
            persist_directory="vector_store", embedding_function=self.embeddings
        )
        self.llm = ChatGroq(model_name="llama-3.1-8b-instant", temperature=0.0)

        self.prompt_template = ChatPromptTemplate.from_messages(
            [
                ("system", SYSTEM_PROMPT),
                (
                    "human",
                    "Current question: {question}\n\n"
                    "Answer using ONLY the Context provided. "
                    "If this is a follow-up, use Conversation History to understand what the user is asking about.",
                ),
            ]
        )

    def get_response(
        self,
        user_question: str,
        chat_history: Optional[list] = None,
        doc_id: Optional[str] = None,
    ) -> ChatResponse:
        chat_history = chat_history or []
        history_text = format_chat_history(chat_history)
        search_query = build_search_query(user_question, chat_history)

        search_kwargs: dict = {"k": RETRIEVAL_K}
        if doc_id:
            search_kwargs["filter"] = {"doc_id": doc_id}

        results_with_scores = self.vector_db.similarity_search_with_score(
            search_query, **search_kwargs
        )

        if not results_with_scores:
            return ChatResponse(answer=OUT_OF_SCOPE_MESSAGE, in_scope=False)

        best_match_doc, distance_score = results_with_scores[0]

        if distance_score > SIMILARITY_THRESHOLD:
            return ChatResponse(answer=OUT_OF_SCOPE_MESSAGE, in_scope=False)

        context_text = "\n\n---\n\n".join(
            [doc.page_content for doc, _ in results_with_scores]
        )

        formatted_messages = self.prompt_template.format_messages(
            context=context_text,
            chat_history=history_text or "No prior conversation.",
            question=user_question,
        )

        response = self.llm.invoke(formatted_messages)
        answer = response.content.strip()

        if self._is_refusal(answer):
            return ChatResponse(answer=OUT_OF_SCOPE_MESSAGE, in_scope=False)

        return ChatResponse(answer=answer, in_scope=True)

    def _is_refusal(self, answer: str) -> bool:
        refusal_phrases = [
            "outside the scope",
            "cannot answer",
            "unable to provide",
            "not in the context",
            "not found in the document",
            "i don't have information",
            "i do not have information",
        ]
        lower = answer.lower()
        return any(phrase in lower for phrase in refusal_phrases)
