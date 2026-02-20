# langgraph_backend.py
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langgraph.checkpoint.sqlite import SqliteSaver

from langchain_ollama import ChatOllama
from langchain_core.messages import BaseMessage,HumanMessage

from typing import TypedDict, Annotated

import sqlite3

# NOTE: change model name if you want. llama3.1 streams well on many setups.
model = ChatOllama(model="llama3.1")

class ChatState(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]

def chat_node(state: ChatState):
    msgs = state["messages"]
    # run model to produce one AIMessage for the given conversation
    response = model.invoke(msgs)
    return {"messages": [response]}

conn=sqlite3.connect(database='chatbot.db',check_same_thread=False)

# persistent checkpointer (MemorySaver)
checkpointer = SqliteSaver(conn=conn)

graph = StateGraph(ChatState)
graph.add_node("chat", chat_node)
graph.add_edge(START, "chat")
graph.add_edge("chat", END)

# compiled workflow with checkpointer
chatbot = graph.compile(checkpointer=checkpointer)

#test

# CONFIG={'configurable':{'thread_id':'thread-2'}}

# response=chatbot.invoke(
#     {'messages':[HumanMessage(content='What is the capital of south korea. Acknowledge my name while answering.')]},
#     config=CONFIG
# )

# print(response)


def retrieve_all_threads():
    all_threads=set()
    for checkpoint in checkpointer.list(None):
        all_threads.add(checkpoint.config['configurable']['thread_id'])
    return list(all_threads)
