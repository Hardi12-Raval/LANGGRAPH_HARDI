#langgraph_rag_backend.py

# import os
# import tempfile
# from typing import TypedDict, Annotated, Optional, Dict, Any

# import requests
# from dotenv import load_dotenv

# # ======================================================
# # ENV
# # ======================================================
# env_path = os.path.join(os.path.dirname(__file__), ".env")
# load_dotenv(env_path)

# os.environ["LANGCHAIN_TRACING_V2"] = "true"
# os.environ["LANGCHAIN_ENDPOINT"] = "https://api.smith.langchain.com"
# os.environ["LANGCHAIN_PROJECT"] = os.getenv("LANGCHAIN_PROJECT", "chatbot_rag")
# os.environ["LANGCHAIN_API_KEY"] = os.getenv("LANGCHAIN_API_KEY", "")

# # ======================================================
# # IMPORTS
# # ======================================================
# from langchain_ollama import ChatOllama, OllamaEmbeddings
# from langchain_text_splitters import RecursiveCharacterTextSplitter
# from langchain_community.document_loaders import PyPDFLoader
# from langchain_community.vectorstores import FAISS
# from langchain_core.messages import BaseMessage, SystemMessage
# from langchain_core.tools import tool

# from langgraph.graph import StateGraph, START
# from langgraph.graph.message import add_messages
# from langgraph.prebuilt import ToolNode, tools_condition
# from langgraph.checkpoint.sqlite import SqliteSaver

# #from langgraph.checkpoint.sqlite.aio import AsyncSqliteSaver

# # ======================================================
# # THREAD TITLES
# # ======================================================
# _THREAD_TITLES: Dict[str, str] = {}

# def set_thread_title(thread_id: str, title: str):
#     _THREAD_TITLES[str(thread_id)] = title.strip()

# def get_thread_title(thread_id: str):
#     return _THREAD_TITLES.get(str(thread_id), f"Chat {str(thread_id)[:6]}")

# # ======================================================
# # LLM
# # ======================================================
# llm = ChatOllama(model="qwen2.5", temperature=0)
# embeddings = OllamaEmbeddings(model="nomic-embed-text")

# # ======================================================
# # PDF RAG
# # ======================================================
# _THREAD_RETRIEVERS: Dict[str, Any] = {}
# _THREAD_METADATA: Dict[str, dict] = {}

# def ingest_pdf(file_bytes: bytes, thread_id: str, filename: str):
#     with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
#         tmp.write(file_bytes)
#         path = tmp.name

#     loader = PyPDFLoader(path)
#     docs = loader.load()

#     splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
#     chunks = splitter.split_documents(docs)

#     vs = FAISS.from_documents(chunks, embeddings)
#     _THREAD_RETRIEVERS[thread_id] = vs.as_retriever(k=4)
#     _THREAD_METADATA[thread_id] = {
#         "filename": filename,
#         "documents": len(docs),
#         "chunks": len(chunks),
#     }
#     return _THREAD_METADATA[thread_id]

# # ======================================================
# # TOOLS
# # ======================================================
# @tool
# def tavily_search(query: str) -> dict:
#     """Search the web using Tavily."""
#     res = requests.post(
#         "https://api.tavily.com/search",
#         json={
#             "api_key": os.getenv("TAVILY_API_KEY"),
#             "query": query,
#             "search_depth": "advanced",
#         },
#         timeout=20,
#     )
#     return res.json()

# @tool
# def rag_tool(query: str, thread_id: str) -> dict:
#     """Retrieve PDF context for this chat."""
#     r = _THREAD_RETRIEVERS.get(thread_id)
#     if not r:
#         return {"error": "No PDF uploaded"}
#     docs = r.invoke(query)
#     return {"context": [d.page_content for d in docs]}

# tools = [tavily_search, rag_tool]
# llm_with_tools = llm.bind_tools(tools)

# # ======================================================
# # STATE
# # ======================================================
# class ChatState(TypedDict):
#     messages: Annotated[list[BaseMessage], add_messages]

# # ======================================================
# # NODE
# # ======================================================
# def chat_node(state: ChatState, config):
#     tid = config["configurable"]["thread_id"]

#     for msg in state["messages"]:
#         if msg.type == "human" and tid not in _THREAD_TITLES:
#             set_thread_title(tid, msg.content[:60])
#             break

#     system = SystemMessage(
#         content="Use rag_tool for PDFs and tavily_search for live data."
#     )
#     response = llm_with_tools.invoke([system] + state["messages"], config=config)
#     return {"messages": [response]}

# # ======================================================
# # GRAPH
# # ======================================================
# graph = StateGraph(ChatState)
# graph.add_node("chat", chat_node)
# graph.add_node("tools", ToolNode(tools))
# graph.add_edge(START, "chat")
# graph.add_conditional_edges("chat", tools_condition)
# graph.add_edge("tools", "chat")

# checkpointer = AsyncSqliteSaver("chatbot.db")
# chatbot = graph.compile(checkpointer=checkpointer)

# # ======================================================
# # HELPERS
# # ======================================================
# async def retrieve_all_threads():
#     threads = set()
#     async for cp in checkpointer.alist(None):
#         threads.add(cp.config["configurable"]["thread_id"])
#     return list(threads)

# def thread_document_metadata(thread_id: str):
#     return _THREAD_METADATA.get(thread_id, {})


#----------------------------------------------------------------------------------------------------------------------------------------------------------------
#perfect code below


# import os
# import tempfile
# import sqlite3
# from typing import TypedDict, Annotated, Optional, Dict, Any

# import requests
# from dotenv import load_dotenv

# # Load environment variables
# env_path = os.path.join(os.path.dirname(__file__), ".env")
# load_dotenv(env_path)

# # LangSmith (optional)
# os.environ["LANGCHAIN_TRACING_V2"] = "true"
# os.environ["LANGCHAIN_ENDPOINT"] = "https://api.smith.langchain.com"
# os.environ["LANGCHAIN_PROJECT"] = os.getenv("LANGCHAIN_PROJECT", "chatbot_rag")
# os.environ["LANGCHAIN_API_KEY"] = os.getenv("LANGCHAIN_API_KEY", "")

# # LangChain + LangGraph imports
# from langchain_ollama import ChatOllama, OllamaEmbeddings
# from langchain_text_splitters import RecursiveCharacterTextSplitter

# from langchain_community.document_loaders import PyPDFLoader
# from langchain_community.vectorstores import FAISS

# from langchain_core.messages import BaseMessage, SystemMessage
# from langchain_core.tools import tool

# from langgraph.graph import StateGraph, START
# from langgraph.graph.message import add_messages
# from langgraph.prebuilt import ToolNode, tools_condition

# from langgraph.checkpoint.sqlite import SqliteSaver   # *** SYNC CHECKPOINTER ***


# # ======================================================
# # THREAD TITLES
# # ======================================================
# _THREAD_TITLES: Dict[str, str] = {}

# def set_thread_title(thread_id: str, title: str):
#     _THREAD_TITLES[str(thread_id)] = title.strip()

# def get_thread_title(thread_id: str):
#     return _THREAD_TITLES.get(str(thread_id), f"Chat {str(thread_id)[:6]}")


# # ======================================================
# # LLM + Embeddings (Ollama)
# # ======================================================
# llm = ChatOllama(model="qwen2.5", temperature=0)
# embeddings = OllamaEmbeddings(model="nomic-embed-text")


# # ======================================================
# # PDF RAG Storage
# # ======================================================
# _THREAD_RETRIEVERS: Dict[str, Any] = {}
# _THREAD_METADATA: Dict[str, dict] = {}

# def _get_retriever(thread_id: Optional[str]):
#     return _THREAD_RETRIEVERS.get(str(thread_id))


# def ingest_pdf(file_bytes: bytes, thread_id: str, filename: str):
#     """Load PDF → chunk → embed → store retriever"""
#     with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
#         tmp.write(file_bytes)
#         pdf_path = tmp.name

#     try:
#         loader = PyPDFLoader(pdf_path)
#         docs = loader.load()

#         splitter = RecursiveCharacterTextSplitter(
#             chunk_size=1000,
#             chunk_overlap=200
#         )

#         chunks = splitter.split_documents(docs)
#         vectorstore = FAISS.from_documents(chunks, embeddings)

#         retriever = vectorstore.as_retriever(
#             search_type="similarity",
#             search_kwargs={"k": 4}
#         )

#         _THREAD_RETRIEVERS[str(thread_id)] = retriever
#         _THREAD_METADATA[str(thread_id)] = {
#             "filename": filename,
#             "documents": len(docs),
#             "chunks": len(chunks)
#         }

#         return _THREAD_METADATA[str(thread_id)]

#     finally:
#         os.remove(pdf_path)


# # ======================================================
# # Tools
# # ======================================================
# TAVILY_KEY = os.getenv("TAVILY_API_KEY")

# @tool
# def tavily_search(query: str) -> dict:
#     """Search the internet using Tavily API and return JSON results."""
#     print("🔥 tavily_search called")
#     url = "https://api.tavily.com/search"

#     payload = {
#         "api_key": TAVILY_KEY,
#         "query": query,
#         "search_depth": "advanced",
#     }

#     try:
#         return requests.post(url, json=payload, timeout=20).json()
#     except Exception as e:
#         return {"error": str(e)}



# @tool
# def rag_tool(query: str, thread_id: str = None) -> dict:
#     """Retrieve relevant PDF chunks for this chat thread."""
#     retriever = _get_retriever(thread_id)
#     if retriever is None:
#         return {"error": "No PDF uploaded yet.", "query": query}

#     results = retriever.invoke(query)
#     return {
#         "query": query,
#         "context": [d.page_content for d in results],
#         "source_file": _THREAD_METADATA.get(str(thread_id), {}).get("filename"),
#     }



# tools = [tavily_search, rag_tool]
# llm_with_tools = llm.bind_tools(tools)


# # ======================================================
# # LangGraph State
# # ======================================================
# class ChatState(TypedDict):
#     messages: Annotated[list[BaseMessage], add_messages]


# # ======================================================
# # Chat Node
# # ======================================================
# def chat_node(state: ChatState, config=None):
#     thread_id = config["configurable"]["thread_id"]

#     # Main system prompt
#     system_prompt = f"""
# You are a helpful AI assistant.

# If question = PDF → call rag_tool(thread_id={thread_id})
# If question = real-time → call tavily_search
# Never hallucinate.
# """

#     messages = [SystemMessage(content=system_prompt)] + state["messages"]

#     # Save first user message as thread title
#     for msg in state["messages"]:
#         if msg.type == "human":
#             if str(thread_id) not in _THREAD_TITLES:
#                 set_thread_title(str(thread_id), msg.content[:60])
#             break

#     response = llm_with_tools.invoke(messages, config=config)
#     return {"messages": [response]}


# tool_node = ToolNode(tools)


# # ======================================================
# # Checkpointer (SYNC ONLY)
# # ======================================================
# conn = sqlite3.connect("chatbot.db", check_same_thread=False)
# checkpointer = SqliteSaver(conn)


# # ======================================================
# # Build Graph
# # ======================================================
# graph = StateGraph(ChatState)
# graph.add_node("chat_node", chat_node)
# graph.add_node("tools", tool_node)

# graph.add_edge(START, "chat_node")
# graph.add_conditional_edges("chat_node", tools_condition)
# graph.add_edge("tools", "chat_node")

# chatbot = graph.compile(checkpointer=checkpointer)


# # ======================================================
# # Thread Helpers
# # ======================================================
# def retrieve_all_threads():
#     threads = []
#     for cp in checkpointer.list(None):   # sync list()
#         threads.append(cp.config["configurable"]["thread_id"])
#     return list(set(threads))


# def thread_document_metadata(thread_id: str):
#     return _THREAD_METADATA.get(str(thread_id), {})


#----------------------------------------------------------------------------------------------------------------------------------------------------------------------------
# langgraph_rag_backend.py

# langgraph_rag_backend.py

import os
import tempfile
from typing import TypedDict, Annotated, Dict, Any, List, Optional

import requests
from dotenv import load_dotenv

# ======================================================
# ENV
# ======================================================
load_dotenv()

# ======================================================
# LANGCHAIN / LANGGRAPH IMPORTS (1.x CORRECT)
# ======================================================
from langchain_ollama import ChatOllama, OllamaEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import PyPDFLoader
from langchain_community.vectorstores import FAISS

from langchain_core.messages import BaseMessage, SystemMessage
from langchain_core.tools import tool

from langgraph.graph import StateGraph, START
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode, tools_condition
from langgraph.checkpoint.memory import MemorySaver

# ======================================================
# CHECKPOINTER
# ======================================================
CHECKPOINTER = MemorySaver()

# ======================================================
# THREAD STORAGE
# ======================================================
_THREAD_RETRIEVERS: Dict[str, Any] = {}
_THREAD_METADATA: Dict[str, Dict[str, Any]] = {}
_THREAD_TITLES: Dict[str, str] = {}

# ======================================================
# LLM
# ======================================================
llm = ChatOllama(
    model="qwen2.5:7b",
    temperature=0.2,
    base_url="http://127.0.0.1:11434",
)


#embeddings = OllamaEmbeddings(model="nomic-embed-text")



embeddings = OllamaEmbeddings(
    model="nomic-embed-text",
    base_url="http://127.0.0.1:11434",
)


# ======================================================
# THREAD HELPERS
# ======================================================
def set_thread_title(thread_id: str, title: str):
    _THREAD_TITLES[thread_id] = title.strip()


def get_thread_title(thread_id: str):
    return _THREAD_TITLES.get(thread_id, f"Chat {thread_id[:6]}")


def retrieve_all_threads():
    return [
        {"thread_id": tid, "title": get_thread_title(tid)}
        for tid in _THREAD_TITLES.keys()
    ]


# ======================================================
# PDF INGESTION
# ======================================================
def ingest_pdf(file_bytes: bytes, thread_id: str, filename: str):
    with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
        tmp.write(file_bytes)
        path = tmp.name

    loader = PyPDFLoader(path)
    docs = loader.load()

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200,
    )
    chunks = splitter.split_documents(docs)

    vs = FAISS.from_documents(chunks, embeddings)

    _THREAD_RETRIEVERS[thread_id] = vs.as_retriever(k=4)
    _THREAD_METADATA[thread_id] = {
        "filename": filename,
        "documents": len(docs),
        "chunks": len(chunks),
    }

    return _THREAD_METADATA[thread_id]


def thread_document_metadata(thread_id: str):
    return _THREAD_METADATA.get(thread_id, {})

# ======================================================
# TOOLS (DOCSTRINGS REQUIRED)
# ======================================================
@tool
def tavily_search(query: str) -> dict:
    """
    Search the web using Tavily for real-time information.
    """
    response = requests.post(
        "https://api.tavily.com/search",
        json={
            "api_key": os.getenv("TAVILY_API_KEY"),
            "query": query,
            "search_depth": "advanced",
        },
        timeout=20,
    )
    return response.json()


# @tool
# def rag_tool(query: str, thread_id: str) -> dict:
#     """
#     Retrieve relevant context from uploaded PDF documents for a chat thread.
#     """
#     retriever = _THREAD_RETRIEVERS.get(thread_id)
#     if not retriever:
#         return {"error": "No PDF uploaded for this chat."}

#     docs = retriever.invoke(query)
#     return {"context": [d.page_content for d in docs]}


# TOOLS = [tavily_search, rag_tool]
# llm_with_tools = llm.bind_tools(TOOLS)


@tool
def rag_tool(query: str) -> dict:
    """
    Retrieve relevant context from uploaded PDF documents
    for the current chat thread.
    """
    # thread_id injected via config
    from langgraph.runtime import get_config

    config = get_config()
    thread_id = config["configurable"]["thread_id"]

    retriever = _THREAD_RETRIEVERS.get(thread_id)
    if not retriever:
        return {"error": "No PDF uploaded for this chat session."}

    docs = retriever.invoke(query)
    return {"context": [d.page_content for d in docs]}


tools = [tavily_search, rag_tool]
llm_with_tools = llm.bind_tools(tools)



# ======================================================
# GRAPH STATE (SINGLE SOURCE OF TRUTH)
# ======================================================
class GraphState(TypedDict):
    messages: Annotated[List[BaseMessage], add_messages]
    thread_id: str
    context: Optional[List[str]]

# ======================================================
# CHAT NODE (NO STATE REDEFINITION)
# ======================================================
def chat_node(state: GraphState, config):
    # ✅ SAFELY RESOLVE THREAD ID
    if "thread_id" not in state:
        state["thread_id"] = config["configurable"]["thread_id"]

    thread_id = state["thread_id"]

    for msg in state["messages"]:
        if msg.type == "human" and thread_id not in _THREAD_TITLES:
            set_thread_title(thread_id, msg.content[:60])
            break
    


    # system = SystemMessage(
    #     content="Use rag_tool for PDFs and tavily_search for live web data."
    # )



    system = SystemMessage(
    content=(
        "You are a factual assistant.\n"
        "- For real-time data (AQI, weather, prices), ALWAYS use tavily_search.\n"
        "- Prefer official sources (CPCB, AQI India, OpenAQ, government dashboards).\n"
        "- Return ONE clear answer, not ranges.\n"
        "- Include date and time if available.\n"
        "- If multiple values exist, say which location you used.\n"
        "- Do NOT summarize multiple articles.\n"
        "- Be concise and factual."
    )
)


    response = llm_with_tools.invoke(
        [system] + state["messages"],
        config=config,
    )

    state["messages"].append(response)
    return state




# ======================================================
# GRAPH BUILDER
# ======================================================
def build_graph():
    graph = StateGraph(GraphState, checkpointer=CHECKPOINTER)

    graph.add_node("chat", chat_node)

    #graph.add_node("tools", ToolNode(TOOLS))
    graph.add_node("tools", ToolNode(tools))

    graph.add_edge(START, "chat")
    graph.add_conditional_edges("chat", tools_condition)
    graph.add_edge("tools", "chat")

    return graph.compile()

# ======================================================
# PUBLIC EXPORT
# ======================================================
chatbot = build_graph()
