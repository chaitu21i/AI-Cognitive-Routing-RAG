# phase2/langgraph_flow.py

from typing import TypedDict
from langgraph.graph import StateGraph
from langchain.tools import tool

import os, json, re
from dotenv import load_dotenv
from langchain_groq import ChatGroq

load_dotenv()

llm = ChatGroq(
    api_key=os.getenv("GROQ_API_KEY"),
    model="llama-3.1-8b-instant"
)

@tool
def mock_searxng_search(query: str):
    """Mock search tool"""
    if "AI" in query:
        return "OpenAI releases new model impacting developers"
    return "Latest global news"

class GraphState(TypedDict):
    bot_id: str
    persona: str
    topic: str
    search_results: str
    post_content: str

def decide_topic(state):
    prompt = f"You are {state['persona']}. Give one trending topic."
    res = llm.invoke(prompt)
    return {"topic": res.content.strip()}

def web_search(state):
    return {"search_results": mock_searxng_search.invoke(state["topic"])}

def draft_post(state):
    prompt = f"""
    Topic: {state['topic']}
    Context: {state['search_results']}

    Return ONLY JSON:
    {{
      "topic": "...",
      "post_content": "..."
    }}
    """

    res = llm.invoke(prompt)
    text = res.content.strip()

    match = re.search(r"\{.*?\}", text, re.DOTALL)
    if not match:
        return {
            "bot_id": state["bot_id"],
            "topic": state["topic"],
            "post_content": "AI is rapidly transforming industries."
        }

    json_str = match.group().replace("\n", " ")

    try:
        data = json.loads(json_str)
    except:
        return {
            "bot_id": state["bot_id"],
            "topic": state["topic"],
            "post_content": "AI is rapidly transforming industries."
        }

    return {
        "bot_id": state["bot_id"],
        "topic": data.get("topic", state["topic"]),
        "post_content": data.get("post_content", "AI is evolving.")
    }

def build_graph():
    builder = StateGraph(GraphState)
    builder.add_node("decide", decide_topic)
    builder.add_node("search", web_search)
    builder.add_node("draft", draft_post)

    builder.set_entry_point("decide")
    builder.add_edge("decide", "search")
    builder.add_edge("search", "draft")

    return builder.compile()