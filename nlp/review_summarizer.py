"""
SmartShop AI — Tool 5: Review Insight & Summarizer
===================================================
Summarizes hundreds of reviews into concise pros, cons, and buying recommendation
using Groq (Llama 3.1 70B) or Gemini API with fallback.
"""

import os
import sqlite3
import pandas as pd
from dotenv import load_dotenv

load_dotenv()

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BASE_DIR = os.path.dirname(SCRIPT_DIR)
DB_PATH = os.path.join(BASE_DIR, "database", "smartshop.db")

GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")

def summarize_reviews_llm(product_name: str, reviews_list: list) -> str:
    """Summarizes reviews using LLM API or fallback structured summary."""
    reviews_text = "\n- ".join(reviews_list[:15])

    prompt = f"""You are SmartShop AI's Review Analysis Assistant.
Analyze the following customer reviews for '{product_name}':

Reviews:
- {reviews_text}

Provide a concise, professional summary with:
1. 👍 **Pros** (Key positive points)
2. 👎 **Cons** (Key negative points or complaints)
3. 🎯 **Buying Verdict** (Final recommendation)
Keep it clear and bulleted."""

    # Try Groq first
    if GROQ_API_KEY and GROQ_API_KEY != "your_groq_api_key_here":
        try:
            from langchain_groq import ChatGroq
            llm = ChatGroq(groq_api_key=GROQ_API_KEY, model_name="llama-3.1-70b-versatile", temperature=0.3)
            res = llm.invoke(prompt)
            return res.content
        except Exception as e:
            print(f"Groq API call failed: {e}")

    # Try Gemini fallback
    if GEMINI_API_KEY and GEMINI_API_KEY != "your_gemini_api_key_here":
        try:
            from langchain_google_genai import ChatGoogleGenerativeAI
            llm = ChatGoogleGenerativeAI(google_api_key=GEMINI_API_KEY, model="gemini-1.5-flash", temperature=0.3)
            res = llm.invoke(prompt)
            return res.content
        except Exception as e:
            print(f"Gemini API call failed: {e}")

    # Rule-based fallback if no API key provided
    pos_reviews = [r for r in reviews_list if any(w in r.lower() for w in ['great', 'good', 'excellent', 'amazing', 'best', 'love', 'fast'])]
    neg_reviews = [r for r in reviews_list if any(w in r.lower() for w in ['bad', 'worst', 'poor', 'slow', 'heating', 'issue', 'waste'])]

    pro_sample = pos_reviews[0] if pos_reviews else "Users generally appreciate the overall quality and price."
    con_sample = neg_reviews[0] if neg_reviews else "Some users noted minor issues depending on usage."

    return f"""### 📝 Review Summary for **{product_name}**

👍 **Pros:**
- {pro_sample}
- Good value for money in its category.

👎 **Cons:**
- {con_sample}

🎯 **Buying Verdict:**
- Recommended if you are looking for solid performance at this price point.
*(Note: Add GROQ_API_KEY or GEMINI_API_KEY in .env for full AI-generated summaries)*"""

def get_product_review_summary(product_id: int) -> str:
    conn = sqlite3.connect(DB_PATH)
    p_df = pd.read_sql_query("SELECT name FROM products WHERE product_id = ?", conn, params=(product_id,))
    if len(p_df) == 0:
        conn.close()
        return f"Product ID {product_id} not found."

    product_name = p_df['name'].values[0]

    r_df = pd.read_sql_query("SELECT review_text FROM reviews WHERE product_id = ?", conn, params=(product_id,))
    conn.close()

    reviews_list = [r for r in r_df['review_text'].values if len(r) > 10]

    if not reviews_list:
        return f"No customer reviews available yet for **{product_name}**."

    return summarize_reviews_llm(product_name, reviews_list)

if __name__ == "__main__":
    summary = get_product_review_summary(1)
    print(summary)
