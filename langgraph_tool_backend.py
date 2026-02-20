# # # # langgraph_tool_backend.py

# # # from langgraph.graph import StateGraph, START, END
# # # from langgraph.graph.message import add_messages
# # # from typing import TypedDict, Annotated

# # # from langchain_core.messages import BaseMessage, HumanMessage, SystemMessage
# # # from langchain_openai import ChatOpenAI

# # # from langgraph.prebuilt import ToolNode, tools_condition
# # # from langchain_community.tools import DuckDuckGoSearchRun
# # # from langchain_core.tools import tool

# # # import yfinance as yf
# # # import sqlite3
# # # from langgraph.checkpoint.sqlite import SqliteSaver


# # # # ============================================================
# # # # SYSTEM MESSAGE: Forces the LLM to ALWAYS use tools
# # # # ============================================================
# # # SYSTEM_MESSAGE = SystemMessage(
# # #     content="""
# # # You MUST ALWAYS call DuckDuckGoSearchRun for any query involving:

# # # - AQI
# # # - weather
# # # - news
# # # - today / now / current
# # # - breaking updates
# # # - incidents
# # # - conflicts
# # # - political events
# # # - any information after 2023

# # # Never answer from your memory.
# # # Use DuckDuckGoSearchRun tool whenever possible.
# # # """
# # # )

# # # # ============================================================
# # # # TOOLS
# # # # ============================================================
# # # search_tool = DuckDuckGoSearchRun(region="us-en")

# # # @tool
# # # def get_stock_price(symbol: str):
# # #     ticker = yf.Ticker(symbol)
# # #     data = ticker.history("1d")
# # #     if data.empty:
# # #         return {"error": "invalid symbol"}
# # #     return {
# # #         "symbol": symbol.upper(),
# # #         "price": float(data["Close"].iloc[-1])
# # #     }

# # # tools = [search_tool, get_stock_price]


# # # # ============================================================
# # # # LLM WITH TOOLS ENABLED
# # # # ============================================================
# # # llm = ChatOpenAI(
# # #     model="gpt-4o-mini",
# # #     temperature=0
# # # ).bind_tools(tools)


# # # # ============================================================
# # # # STATE
# # # # ============================================================
# # # class ChatState(TypedDict):
# # #     messages: Annotated[list[BaseMessage], add_messages]


# # # # ============================================================
# # # # CHAT NODE – ALWAYS APPLIES SYSTEM PROMPT
# # # # ============================================================
# # # def chat_node(state: ChatState):
# # #     messages = [SYSTEM_MESSAGE] + state["messages"]

# # #     print("\n📥 LLM INPUT:", messages)  # DEBUG

# # #     resp = llm.invoke(messages)

# # #     print("📤 LLM RAW OUTPUT:", resp)  # DEBUG

# # #     return {"messages": [resp]}


# # # # ============================================================
# # # # TOOL NODE
# # # # ============================================================
# # # tool_node = ToolNode(tools)


# # # # ============================================================
# # # # GRAPH WIRING (THE REAL FIX)
# # # # ============================================================
# # # graph = StateGraph(ChatState)

# # # # Add nodes
# # # graph.add_node("chat", chat_node)
# # # graph.add_node("tools", tool_node)

# # # # Start → chat
# # # graph.add_edge(START, "chat")

# # # # IF LLM triggers tool → go to tool node  
# # # # ELSE → finish
# # # graph.add_conditional_edges(
# # #     "chat",
# # #     tools_condition,
# # #     {
# # #         "tools": "tools",
# # #         "end": END
# # #     }
# # # )

# # # # After tool → go back to chat
# # # graph.add_edge("tools", "chat")


# # # # ============================================================
# # # # CHECKPOINTER (SQLite)
# # # # ============================================================
# # # conn = sqlite3.connect("chatbot.db", check_same_thread=False)
# # # checkpointer = SqliteSaver(conn)

# # # chatbot = graph.compile(checkpointer=checkpointer)


# # # # ============================================================
# # # # HELPER – FETCH THREADS
# # # # ============================================================
# # # def retrieve_all_threads():
# # #     threads = set()
# # #     for chk in checkpointer.list(None):
# # #         threads.add(chk.config["configurable"]["thread_id"])
# # #     return list(threads)



# # # langgraph_tool_backend.py
# # import sqlite3
# # from typing import TypedDict, Annotated

# # from langgraph.graph import StateGraph, START, END
# # from langgraph.graph.message import add_messages
# # from langgraph.prebuilt import ToolNode, tools_condition
# # from langgraph.checkpoint.sqlite import SqliteSaver


# # from langchain_core.messages import (
# #     BaseMessage,
# #     HumanMessage,
# #     SystemMessage
# # )

# # # --------- CHOOSE MODEL (OLLAMA OR OPENAI) ----------
# # from langchain_ollama import ChatOllama
# # #from langchain_openai import ChatOpenAI

# # USE_OLLAMA = False   # 👉 change to True if you want qwen2.5
# # llm = ChatOllama(model="qwen2.5")

# # # if USE_OLLAMA:
# # #     llm = ChatOllama(model="qwen2.5")
# # # else:
# # #     llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)

# # # --------- TOOLS ----------
# # from langchain_community.tools import DuckDuckGoSearchRun
# # from langchain_core.tools import tool
# # import yfinance as yf

# # search_tool = DuckDuckGoSearchRun(region="in-en", safe="off")

# # @tool
# # def get_stock_price(symbol: str) -> dict:
# #     """Fetch latest stock price using yfinance."""
# #     ticker = yf.Ticker(symbol)
# #     data = ticker.history(period="1d")
# #     if data.empty:
# #         return {"error": "Invalid symbol"}
# #     return {
# #         "symbol": symbol.upper(),
# #         "latest_price": float(data["Close"].iloc[-1])
# #     }

# # @tool
# # def calculator(a: float, b: float, op: str) -> dict:
# #     """Basic arithmetic calculator."""
# #     try:
# #         if op == "add": return {"result": a + b}
# #         if op == "sub": return {"result": a - b}
# #         if op == "mul": return {"result": a * b}
# #         if op == "div":
# #             if b == 0: return {"error": "division by zero"}
# #             return {"result": a / b}
# #         return {"error": "invalid op"}
# #     except Exception as e:
# #         return {"error": str(e)}

# # tools = [search_tool, get_stock_price, calculator]

# # llm_with_tools = llm.bind_tools(tools)

# # # --------- SYSTEM MESSAGE TO FORCE TOOL USAGE ----------
# # SYSTEM_MESSAGE = SystemMessage(content="""
# # You MUST ALWAYS call DuckDuckGoSearchRun for:
# # - news
# # - latest updates
# # - incidents
# # - conflicts
# # - political events
# # - anything time-sensitive

# # For stock price → ALWAYS call get_stock_price.

# # For math → ALWAYS call calculator.

# # NEVER answer from your own knowledge.
# # """)

# # # --------- STATE ---------
# # class ChatState(TypedDict):
# #     messages: Annotated[list[BaseMessage], add_messages]


# # # --------- NODES ---------
# # def chat_node(state: ChatState):
# #     messages = [SYSTEM_MESSAGE] + state["messages"]
# #     response = llm_with_tools.invoke(messages)
# #     return {"messages": [response]}

# # tool_node = ToolNode(tools)

# # # --------- MEMORY / SQLITE ---------
# # conn = sqlite3.connect("chatbot.db", check_same_thread=False)
# # checkpointer = SqliteSaver(conn=conn)

# # # --------- GRAPH ---------
# # graph = StateGraph(ChatState)
# # graph.add_node("chat_node", chat_node)
# # graph.add_node("tools", tool_node)

# # graph.add_edge(START, "chat_node")
# # graph.add_conditional_edges("chat_node", tools_condition)
# # graph.add_edge("tools", "chat_node")

# # chatbot = graph.compile(checkpointer=checkpointer)

# # # --------- LIST THREADS ---------
# # def retrieve_all_threads():
# #     ids = set()
# #     for cp in checkpointer.list(None):
# #         ids.add(cp.config["configurable"]["thread_id"])
# #     return list(ids)


# # langgraph_tool_backend.py

# # langgraph_tool_backend.py

# # langgraph_tool_backend.py

# # langgraph_tool_backend.py

# # langgraph_tool_backend.py

# # langgraph_tool_backend.py

# import sqlite3
# from typing import TypedDict, Annotated

# from langgraph.graph import StateGraph, START, END
# from langgraph.graph.message import add_messages
# from langgraph.checkpoint.sqlite import SqliteSaver

# from langgraph.prebuilt import ToolNode
# from langchain_core.messages import BaseMessage, AIMessage

# from langchain_ollama import ChatOllama
# from langchain_community.tools import DuckDuckGoSearchRun
# from langchain_core.tools import tool
# import yfinance as yf
# from langchain_mcp_adapters.client import MultiServerMCPClient
# import sys


# print("🔥 USING RULE-BASED BACKEND v2.0")   # DEBUG MARKER


# client = MultiServerMCPClient({
#     "search": {
#         "transport": "stdio",
#         "command": sys.executable,
#         "args": ["main.py"],
#         "cwd": "D:/hardi_Langchain/LANGGRAPH_HARDI/MCP_SERVERS"
#     }
# })


# # --------------------------
# # MODEL (Ollama)
# # --------------------------
# llm = ChatOllama(
#     model="qwen2.5",
#     temperature=0
# )


# # --------------------------
# # TOOLS
# # --------------------------
# duck = DuckDuckGoSearchRun(region="us-en", safe="off")


# @tool
# def search(query: str) -> str:
#     """Search DuckDuckGo for real-time info"""
#     print("🔥 TOOL CALLED -> search")
#     return duck.run(query)


# @tool
# def get_stock_price(symbol: str) -> dict:
#     """Fetch stock price using yfinance"""
#     t = yf.Ticker(symbol)
#     d = t.history("1d")
#     if d.empty:
#         return {"error": "Invalid symbol"}
#     return {"symbol": symbol.upper(), "price": float(d['Close'].iloc[-1])}


# @tool
# def calculator(a: float, b: float, op: str) -> dict:
#     """Perform basic arithmetic"""
#     if op == "add": return {"result": a + b}
#     if op == "sub": return {"result": a - b}
#     if op == "mul": return {"result": a * b}
#     if op == "div":
#         if b == 0: return {"error": "division by zero"}
#         return {"result": a / b}
#     return {"error": "invalid operation"}


# tools = [search, get_stock_price, calculator]


# # --------------------------
# # RULE ENGINE (CORE LOGIC)
# # --------------------------

# def needs_search_tool(text: str) -> bool:
#     keywords = [
#         "today", "now", "latest", "current",
#         "news", "update", "updates",
#         "incident", "happened",
#         "conflict", "war", "attack",
#         "aqi", "air quality", "weather"
#     ]
#     text = text.lower()
#     return any(k in text for k in keywords)


# def needs_stock_tool(text: str) -> bool:
#     return "stock" in text.lower() or "price" in text.lower()


# # --------------------------
# # STATE
# # --------------------------

# class ChatState(TypedDict):
#     messages: Annotated[list[BaseMessage], add_messages]


# # --------------------------
# # CHAT NODE
# # --------------------------

# def chat_node(state: ChatState):
#     user_msg = state["messages"][-1].content

#     # 1️⃣ decide tool
#     if needs_search_tool(user_msg):
#         print("🔥 Rule: Search Tool Triggered")
#         tool_result = search.run(user_msg)

#         summary = llm.invoke(
#             f"Summarize this information for the user:\n\n{tool_result}"
#         )

#         return {
#             "messages": [
#                 AIMessage(content="🛠 Using tool: search ..."),
#                 AIMessage(content=summary.content),
#             ]
#         }

#     if needs_stock_tool(user_msg):
#         symbol = user_msg.split()[-1].upper()
#         print("🔥 Rule: Stock Tool Triggered:", symbol)
        
#         tool_result = get_stock_price.run(symbol)

#         summary = llm.invoke(
#             f"Explain this stock data:\n{tool_result}"
#         )

#         return {
#             "messages": [
#                 AIMessage(content=f"🛠 Using tool: get_stock_price ({symbol})"),
#                 AIMessage(content=summary.content),
#             ]
#         }

#     # 2️⃣ fallback → normal LLM
#     print("⚠️ No tool used → normal LLM")
#     out = llm.invoke(user_msg)
#     return {"messages": [AIMessage(content=out.content)]}


# # --------------------------
# # GRAPH
# # --------------------------
# tools = await client.get_tools()
# llm_with_tools = llm.bind_tools(tools)
# tool_node = ToolNode(tools)


# conn = sqlite3.connect("chatbot.db", check_same_thread=False)
# checkpointer = SqliteSaver(conn)

# graph = StateGraph(ChatState)
# graph.add_node("chat", chat_node)
# graph.add_edge(START, "chat")
# graph.add_edge("chat", END)

# chatbot = graph.compile(checkpointer=checkpointer)


# # --------------------------
# # THREAD FETCH
# # --------------------------
# def retrieve_all_threads():
#     ids = set()
#     for cp in checkpointer.list(None):
#         ids.add(cp.config["configurable"]["thread_id"])
#     return list(ids)


import sqlite3
import sys
import asyncio
from typing import TypedDict, Annotated

from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.prebuilt import ToolNode, tools_condition

from langchain_ollama import ChatOllama
from langchain_core.messages import BaseMessage

# MCP client
from langchain_mcp_adapters.client import MultiServerMCPClient


print("🔥 USING MCP TOOL BACKEND v3.0")


# ------------------------------
# 1) MODEL
# ------------------------------
llm = ChatOllama(
    model="qwen2.5",
    temperature=0
)


# ------------------------------
# 2) MCP CLIENT (Tavily Search Server)
# ------------------------------
client = MultiServerMCPClient({
    "search": {
        "transport": "stdio",
        "command": sys.executable,
        "args": ["main.py"],    # your Tavily MCP server
        "cwd": "D:/hardi_Langchain/LANGGRAPH_HARDI/MCP_SERVERS"
    }
})


# ------------------------------
# 3) GET MCP TOOLS (async → sync wrapper)
# ------------------------------
async def load_mcp_tools():
    return await client.get_tools()

tools = asyncio.run(load_mcp_tools())
llm_with_tools = llm.bind_tools(tools)

tool_node = ToolNode(tools)


# ------------------------------
# 4) STATE
# ------------------------------
class ChatState(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]


# ------------------------------
# 5) CHAT NODE
# ------------------------------
def chat_node(state: ChatState):
    response = llm_with_tools.invoke(state["messages"])
    return {"messages": [response]}


# ------------------------------
# 6) MEMORY + GRAPH
# ------------------------------
conn = sqlite3.connect("chatbot.db", check_same_thread=False)
checkpointer = SqliteSaver(conn)

graph = StateGraph(ChatState)
graph.add_node("chat_node", chat_node)
graph.add_node("tools", tool_node)

graph.add_edge(START, "chat_node")

# If tool needed → go to tools, else end
graph.add_conditional_edges("chat_node", tools_condition)

graph.add_edge("tools", "chat_node")

chatbot = graph.compile(checkpointer=checkpointer)


# ------------------------------
# 7) THREAD FETCH
# ------------------------------
def retrieve_all_threads():
    ids = set()
    for cp in checkpointer.list(None):
        ids.add(cp.config["configurable"]["thread_id"])
    return list(ids)

