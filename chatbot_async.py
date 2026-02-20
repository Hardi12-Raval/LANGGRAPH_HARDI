from langgraph.graph import StateGraph, START, END
from dotenv import load_dotenv

# ❌ WRONG: from langchain_openai import ChatOpenAI
# ✅ RIGHT:
from langchain_ollama import ChatOllama

from typing import TypedDict, Annotated
from langchain_core.messages import BaseMessage, HumanMessage
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode, tools_condition
from langchain_core.tools import tool
import asyncio

load_dotenv()

# -----------------------------------
# USE OLLAMA (NO API KEY REQUIRED)
# -----------------------------------
llm = ChatOllama(model="qwen2.5", temperature=0)

# -----------------------------------
# TOOL
# -----------------------------------
@tool
def calculator(a: float, b: float, op: str) -> dict:
    """Perform basic arithmetic"""
    if op == "add": return {"result": a + b}
    if op == "sub": return {"result": a - b}
    if op == "mul": return {"result": a * b}
    if op == "div":
        if b == 0:
            return {"error": "division by zero"}
        return {"result": a / b}
    return {"error": "invalid operation"}

tools = [calculator]
llm_with_tools = llm.bind_tools(tools)

# -----------------------------------
# STATE
# -----------------------------------
class ChatState(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]

# -----------------------------------
# BUILD GRAPH
# -----------------------------------
def build_graph():
    def chat_node(state: ChatState):
        messages = state["messages"]
        response = llm_with_tools.invoke(messages)
        return {"messages": [response]}

    tool_node = ToolNode(tools)

    graph = StateGraph(ChatState)
    graph.add_node("chat_node", chat_node)
    graph.add_node("tools", tool_node)

    graph.add_edge(START, "chat_node")
    graph.add_conditional_edges("chat_node", tools_condition)
    graph.add_edge("tools", "chat_node")

    chatbot = graph.compile()
    return chatbot


# -----------------------------------
# ASYNC MAIN
# -----------------------------------
async def main():
    chatbot = build_graph()

    result = await chatbot.ainvoke({
        "messages": [
            HumanMessage(
                content="Find the modulus of 123456 and 23 and describe it like a cricket commentator."
            )
        ]
    })

    print(result["messages"][-1].content)


if __name__ == "__main__":
    asyncio.run(main())
