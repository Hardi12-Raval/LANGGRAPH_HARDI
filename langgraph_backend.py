# langgraph_backend.py
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langgraph.checkpoint.memory import MemorySaver

from langchain_ollama import ChatOllama
from langchain_core.messages import BaseMessage

from typing import TypedDict, Annotated

# NOTE: change model name if you want. llama3.1 streams well on many setups.
model = ChatOllama(model="llama3.1")

class ChatState(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]

def chat_node(state: ChatState):
    msgs = state["messages"]
    # run model to produce one AIMessage for the given conversation
    response = model.invoke(msgs)
    return {"messages": [response]}

# persistent checkpointer (MemorySaver)
checkpointer = MemorySaver()

graph = StateGraph(ChatState)
graph.add_node("chat", chat_node)
graph.add_edge(START, "chat")
graph.add_edge("chat", END)

# compiled workflow with checkpointer
chatbot = graph.compile(checkpointer=checkpointer)
