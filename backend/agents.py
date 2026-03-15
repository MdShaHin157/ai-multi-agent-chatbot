from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.agents import initialize_agent, AgentType
from langchain.tools import Tool
from langchain.memory import ConversationBufferMemory

from backend.search import web_search
from backend.rag import search_pdf
from backend.ocr import image_to_text
from dotenv import load_dotenv

from langchain_community.llms import HuggingFacePipeline
from transformers import pipeline

import os

load_dotenv()

# -----------------------------
# LLM LOADERS
# -----------------------------

def load_primary_llm():
    """Load Gemini model"""
    return ChatGoogleGenerativeAI(
        model="gemini-2.0-flash",
        temperature=0.3
    )


# Load fallback model once
fallback_pipe = pipeline(
    "text2text-generation",
    model="google/flan-t5-base",
    max_new_tokens=256
)

fallback_llm = HuggingFacePipeline(pipeline=fallback_pipe)


def load_fallback_llm():
    print("⚠ Using fallback model: flan-t5-base")
    return fallback_llm


# -----------------------------
# INITIALIZATION
# -----------------------------

try:
    llm = load_primary_llm()
except Exception as e:
    print(f"Primary LLM failed: {e}")
    llm = load_fallback_llm()


# Chat memory
memory = ConversationBufferMemory(
    memory_key="chat_history",
    return_messages=True
)


# -----------------------------
# TOOLS
# -----------------------------

def web_tool(query):
    context, sources = web_search(query)
    return context + "\n\nSources:\n" + "\n".join(sources)


def pdf_tool(query):
    context, sources = search_pdf(query)

    if not context:
        return "No relevant information found in uploaded documents."

    return context + "\n\nSources:\n" + "\n".join(sources)


def ocr_tool(image_path):
    return image_to_text(image_path)


tools = [
    Tool(
        name="Web Search",
        func=web_tool,
        description="Use this when the question requires latest or internet information."
    ),
    Tool(
        name="PDF Search",
        func=pdf_tool,
        description="Use this when the user asks about uploaded documents or PDFs."
    ),
    Tool(
        name="OCR Image",
        func=ocr_tool,
        description="Use this when the user provides an image to extract text."
    )
]


# -----------------------------
# AGENT
# -----------------------------

agent = initialize_agent(
    tools=tools,
    llm=llm,
    agent=AgentType.ZERO_SHOT_REACT_DESCRIPTION,
    memory=memory,
    verbose=True,
    handle_parsing_errors=True
)


# -----------------------------
# MAIN CHATBOT FUNCTION
# -----------------------------

def run_chatbot(query):
    """Main chatbot runner with smart routing"""

    query_lower = query.lower().strip()

    # Fast greeting responses
    greetings = ["hello", "hi", "hey", "good morning", "good evening"]
    if query_lower in greetings:
        return "Hello! 👋 How can I assist you today?"

    # Questions that do NOT need tools
    simple_questions = [
        "who are you",
        "what are you",
        "what can you do",
        "your name"
    ]

    if any(q in query_lower for q in simple_questions):
        try:
            response = llm.invoke(query)
            return response.content
        except Exception as e:
            return f"Error: {str(e)}"

    # Otherwise use the agent (tools)
    try:
        response = agent.invoke({"input": query})
        return response["output"]

    except Exception as e:
        err_msg = str(e).lower()
        print(f"Agent error: {e}")

        if "iteration limit" in err_msg:
            return "I'm having trouble deciding which tool to use. Please ask a more specific question."

        return f"⚠ Error occurred: {str(e)}"