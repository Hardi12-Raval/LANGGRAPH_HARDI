# langgraph_mcp_backend.py
import os
import asyncio
import threading
import requests
import aiosqlite
from dotenv import load_dotenv

from typing import TypedDict, Annotated

from langchain_core.messages import BaseMessage
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langgraph.checkpoint.sqlite.aio import AsyncSqliteSaver
from langgraph.prebuilt import ToolNode, tools_condition

from langchain_ollama import ChatOllama
from langchain_core.tools import tool, BaseTool
from langchain_mcp_adapters.client import MultiServerMCPClient

from dotenv import load_dotenv
load_dotenv()

os.environ["LANGCHAIN_TRACING_V2"] = "true"


# ============================== ASYNC LOOP ===============================
_ASYNC_LOOP = asyncio.new_event_loop()
threading.Thread(target=_ASYNC_LOOP.run_forever, daemon=True).start()

def submit_async_task(coro):
    return asyncio.run_coroutine_threadsafe(coro, _ASYNC_LOOP)

def run_async(coro):
    return submit_async_task(coro).result()


# ============================== 1. LLM ===============================
llm = ChatOllama(
    model="qwen2.5",
    temperature=0
)


# ============================== 2. TOOLS ===============================
TAVILY_KEY = os.getenv("TAVILY_API_KEY")

@tool
def tavily_search(query: str) -> str:
    """Search the internet using Tavily API."""
    print("🔥 TOOL CALLED → tavily_search")
    url = "https://api.tavily.com/search"
    payload = {
        "api_key": TAVILY_KEY,
        "query": query,
        "search_depth": "advanced"
    }
    try:
        res = requests.post(url, json=payload, timeout=20).json()
        return str(res.get("results", res))
    except Exception as e:
        return f"Tavily error: {e}"


# Optional MCP servers
client = MultiServerMCPClient({})

def load_mcp_tools() -> list[BaseTool]:
    try:
        return run_async(client.get_tools())
    except:
        return []

mcp_tools = load_mcp_tools()
tools = [tavily_search, *mcp_tools]

llm_with_tools = llm.bind_tools(tools)


# ============================== 3. STATE ===============================
class ChatState(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]


# ============================== 4. CHAT NODE ===========================
async def chat_node(state: ChatState):
    resp = await llm_with_tools.ainvoke(state["messages"])
    return {"messages": [resp]}


tool_node = ToolNode(tools)


# ============================== 5. CHECKPOINTER =======================
async def _init_checkpointer():
    conn = await aiosqlite.connect("chatbot.db")
    return AsyncSqliteSaver(conn)

checkpointer = run_async(_init_checkpointer())


# ============================== 6. GRAPH ===============================
graph = StateGraph(ChatState)

graph.add_node("chat_node", chat_node)
graph.add_edge(START, "chat_node")

graph.add_node("tools", tool_node)
graph.add_conditional_edges("chat_node", tools_condition)
graph.add_edge("tools", "chat_node")

chatbot = graph.compile(checkpointer=checkpointer)


# ============================== 7. THREAD LISTING ======================
async def _alist_threads():
    threads = set()
    async for cp in checkpointer.alist(None):
        threads.add(cp.config["configurable"]["thread_id"])
    return list(threads)

def retrieve_all_threads():
    return run_async(_alist_threads())
