from langgraph.graph import StateGraph, START
from dotenv import load_dotenv
from langchain_ollama import ChatOllama
from langchain_mcp_adapters.client import MultiServerMCPClient
import sys
import asyncio

from typing import TypedDict, Annotated
from langchain_core.messages import BaseMessage, HumanMessage
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode, tools_condition

load_dotenv()

llm = ChatOllama(model="qwen2.5", temperature=0)

client = MultiServerMCPClient({
    "arith": {
        "transport": "stdio",
        "command": sys.executable,
        "args": ["main.py"],
        "cwd": "D:/hardi_Langchain/LANGGRAPH_HARDI/MCP_SERVERS"
    }
})



class ChatState(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]

async def build_graph():
    tools = await client.get_tools()
    print("Tools Loaded:", tools)

    llm_with_tools = llm.bind_tools(tools)

    def chat_node(state: ChatState):
        response = llm_with_tools.invoke(state["messages"])
        return {"messages": [response]}

    tool_node = ToolNode(tools)

    graph = StateGraph(ChatState)
    graph.add_node("chat_node", chat_node)
    graph.add_node("tools", tool_node)

    graph.add_edge(START, "chat_node")
    graph.add_conditional_edges("chat_node", tools_condition)
    graph.add_edge("tools", "chat_node")

    return graph.compile()

async def main():
    chatbot = await build_graph()

    result = await chatbot.ainvoke({
        "messages": [HumanMessage(content="what is today's AQI level of delhi?")]
    })

    print("\nAI Response:\n", result["messages"][-1].content)

if __name__ == "__main__":
    asyncio.run(main())
