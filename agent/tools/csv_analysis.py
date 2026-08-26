"""
CSV Analysis Tool
-----------------
Analyzes uploaded CSV files using pandas and LLM.
"""

import pandas as pd
from rag.prompt_templates import CSV_ANALYSIS_PROMPT
from agent.ceo.ceo_agent import llm
from langchain_core.prompts import PromptTemplate

def analyze_csv_file(file_path: str, user_query: str = "Analyze dataset summary and key insights") -> str:
    try:
        df = pd.read_csv(file_path)
        summary_str = f"Shape: {df.shape}\nColumns: {list(df.columns)}\n\nFirst 5 rows:\n{df.head().to_string()}\n\nDescribe:\n{df.describe(include='all').to_string()}"

        prompt = PromptTemplate.from_template(CSV_ANALYSIS_PROMPT)
        formatted_prompt = prompt.format(csv_summary=summary_str, user_query=user_query)

        res = llm.invoke(formatted_prompt)
        return res.content if hasattr(res, 'content') else str(res)
    except Exception as e:
        return f"Error analyzing CSV file: {str(e)}"
