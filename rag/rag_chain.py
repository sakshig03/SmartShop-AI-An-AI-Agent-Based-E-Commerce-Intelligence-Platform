"""
SmartShop AI — RAG Chain
=========================
Implements Retrieval-Augmented Generation (RAG) for shopping questions.
Combines ChromaDB vector retrieval with Groq / Gemini LLMs.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  LangChain 1.3.9 — RAG Pattern Explained
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

RAG (Retrieval-Augmented Generation) is a pattern where:
  1. A RETRIEVER searches a vector store for relevant documents
  2. Those documents become CONTEXT injected into a prompt
  3. An LLM generates an ANSWER based on the context

LangChain 1.3.9 RAG Flow:
  question
     │
     ▼
  retriever.retrieve(question)        ← ChromaDB similarity search
     │
     ▼
  relevant_docs (list of dicts)
     │
     ▼
  format into context string
     │
     ▼
  prompt = RAG_SYSTEM_PROMPT.format(context=..., question=...)
     │
     ▼
  llm.invoke(prompt)                  ← ChatGroq or ChatGoogleGenerativeAI
     │
     ▼
  response.content                    ← Final text answer

Key LangChain 1.3.9 methods used:
  - llm.invoke(prompt_string)   → sends text prompt, returns AIMessage
  - response.content            → extract text from AIMessage
  - ChatGroq(...)               → Groq LLM wrapper (langchain_groq)
  - ChatGoogleGenerativeAI(...) → Gemini LLM wrapper (langchain_google_genai)

Both ChatGroq and ChatGoogleGenerativeAI implement the same
BaseChatModel interface, so they are fully interchangeable.
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
"""

import os
from dotenv import load_dotenv

from rag.retriever       import rag_retriever
from rag.prompt_templates import RAG_SYSTEM_PROMPT, GENERAL_LLM_FALLBACK_PROMPT

load_dotenv()

GROQ_API_KEY   = os.getenv("GROQ_API_KEY", "")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")


def answer_rag_question(
    question: str,
    top_k: int = 5,
    platform_filter: str = None,
) -> str:
    """
    Full RAG pipeline: retrieves relevant products then generates an LLM answer.
    If matching data is found in local DB, answers strictly from local dataset.
    Otherwise, falls back to general LLM knowledge with a clear note.
    """

    # ── Step 1: Retrieve relevant products from ChromaDB / SQLite ─────
    products = rag_retriever.retrieve_relevant_products(
        question, top_k=top_k, platform_filter=platform_filter
    )

    # ── Step 2: Format prompt based on local data availability ─────────
    context_str = ""  # ensure always defined even when products is empty
    if products:
        context_lines = []
        for p in products:
            line = (
                f"- [{p.get('platform', 'N/A').title()}] "
                f"{p.get('name', 'Product')} "
                f"| Price: ₹{p.get('price', 0):,} "
                f"| Rating: {p.get('rating', 'N/A')}⭐"
            )
            context_lines.append(line)
        context_str = "\n".join(context_lines)

        # Inject context and question into strict local RAG prompt
        formatted_prompt = RAG_SYSTEM_PROMPT.format(
            context=context_str,
            question=question,
        )
    else:
        # No local data found → fall back to general LLM prompt
        formatted_prompt = GENERAL_LLM_FALLBACK_PROMPT.format(
            question=question,
        )


    # ── Step 3: Call LLM — try Groq first, then Gemini ─────────────────

    # LangChain 1.3.9: ChatGroq wraps the Groq API as a chat model.
    # llm.invoke(text) sends a text prompt.
    # The response is an AIMessage object; .content gives the text.
    if GROQ_API_KEY and GROQ_API_KEY != "your_groq_api_key_here":
        try:
            from langchain_groq import ChatGroq
            llm = ChatGroq(
                groq_api_key=GROQ_API_KEY,
                model_name="openai/gpt-oss-120b",
                temperature=0.2,
            )
            response = llm.invoke(formatted_prompt)  # Returns AIMessage
            return response.content                   # Extract text
        except Exception as e:
            print(f"[RAG] Groq API call failed: {e}")

    # LangChain 1.3.9: ChatGoogleGenerativeAI wraps the Gemini API.
    # Same interface as ChatGroq — invoke() → AIMessage → .content
    if GEMINI_API_KEY and GEMINI_API_KEY != "your_gemini_api_key_here":
        try:
            from langchain_google_genai import ChatGoogleGenerativeAI
            llm = ChatGoogleGenerativeAI(
                google_api_key=GEMINI_API_KEY,
                model="gemini-1.5-flash",
                temperature=0.2,
            )
            response = llm.invoke(formatted_prompt)  # Returns AIMessage
            return response.content                   # Extract text
        except Exception as e:
            print(f"[RAG] Gemini API call failed: {e}")

    # ── Fallback: Return context directly if no LLM API key is available ─
    return f"🛒 **SmartShop Recommendations for '{question}'**:\n\n{context_str}"


def answer(query: str) -> dict:
    """
    Wrapper called by rag_agent.py.
    Returns {answer: str, sources: list}.
    """
    text = answer_rag_question(query)
    return {"answer": text, "sources": []}


# ------------------------------------------------------------------
# Quick test — run this file directly
# ------------------------------------------------------------------
if __name__ == "__main__":
    result = answer_rag_question("gaming laptop under 60000")
    print(result)
