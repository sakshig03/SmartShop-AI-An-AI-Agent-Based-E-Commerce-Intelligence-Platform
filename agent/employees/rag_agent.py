"""
RAG Agent
---------
Answers knowledge questions using ChromaDB retriever + LLM.
Calls rag/rag_chain.py.
"""

from typing import Dict, Any, Optional


def run(query: str) -> Dict[str, Any]:
    """
    Answer a knowledge query using RAG pipeline.
    """
    try:
        from rag.rag_chain import answer
        result = answer(query)
        md = f"""### 📚 Knowledge Answer

{result.get('answer', 'No answer found.')}

**Sources**: {', '.join(result.get('sources', [])) or 'N/A'}
"""
        return {
            "answer": result.get("answer", ""),
            "sources": result.get("sources", []),
            "formatted_output": md,
        }
    except Exception as e:
        return {
            "answer": "",
            "sources": [],
            "formatted_output": f"❌ RAG pipeline error: {e}",
        }
