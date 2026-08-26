"""
CEO Planner
===========

The Planner is responsible for understanding the user's query
and creating a structured ExecutionPlan.

It DOES NOT search products.
It DOES NOT call tools.
It ONLY creates a plan.
"""

import os

from dotenv import load_dotenv

from langchain_core.prompts import ChatPromptTemplate
from langchain_groq import ChatGroq

from .prompt import CEO_SYSTEM_PROMPT
from .execution_plan import ExecutionPlan

load_dotenv()


class CEOPlanner:

    def __init__(self):

        self.llm = ChatGroq(
            api_key=os.getenv("GROQ_API_KEY"),
            model="openai/gpt-oss-120b",
            temperature=0
        )

        self.prompt = ChatPromptTemplate.from_messages(
            [
                ("system", CEO_SYSTEM_PROMPT),
                ("human", "{query}")
            ]
        )

        # Modern LangChain Structured Output
        self.chain = (
            self.prompt
            | self.llm.with_structured_output(ExecutionPlan)
        )

    def create_plan(self, query: str) -> ExecutionPlan:

        plan = self.chain.invoke(
            {
                "query": query
            }
        )

        plan.user_query = query

        return plan