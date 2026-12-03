"""
llm_chain.py
============
Builds the RAG prompt template and LLM chain.

Uses Google Gemini (gemini-1.5-flash) as the language model — free tier
available at https://aistudio.google.com. The prompt strictly instructs
the model to answer ONLY from the provided context, preventing
hallucination.
"""

import os

from langchain_core.prompts import PromptTemplate
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.output_parsers import StrOutputParser

# --------------- Prompt Template ---------------
RAG_PROMPT_TEMPLATE = """You are a helpful, accurate document assistant.
Use ONLY the context provided below to answer the user's question.
If the answer is not found in the context, say "I could not find the answer in the uploaded document."

CONTEXT:
{context}

QUESTION:
{question}

ANSWER (be concise and cite relevant details from the context):"""

RAG_PROMPT = PromptTemplate(
    input_variables=["context", "question"],
    template=RAG_PROMPT_TEMPLATE,
)


def get_rag_chain():
    """
    Build and return a LangChain LCEL chain: Prompt → LLM → String parser.

    The chain expects a dict with keys ``context`` and ``question``.

    Returns
    -------
    RunnableSequence
        A chain that produces a plain-text answer string.
    """
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key:
        raise ValueError(
            "GOOGLE_API_KEY not found. "
            "Create a .env file with your key (see .env.example)."
        )

    llm = ChatGoogleGenerativeAI(
        model="gemini-3.8-flash",
        google_api_key=api_key,
        temperature=0.3,
        convert_system_message_to_human=True,
    )

    chain = RAG_PROMPT | llm | StrOutputParser()
    return chain
