from langgraph.graph import StateGraph, START, END
from langchain_ollama import ChatOllama
from typing import TypedDict, Annotated,Literal
from dotenv import load_dotenv
from pydantic import BaseModel, Field
import operator
from langchain_core.messages import SystemMessage,HumanMessage,add_messages

load_dotenv()

model=ChatOllama(model="phi3:mini")

class ChatState(TypedDict):
    messages:Annotated[list[BaseMessage],add_messages]

def chat_node(state:ChatState):
    messages=state['messages']

    response=model.invoke(messages)

    return {'messages':[response]}


graph=StateGraph(ChatState)

#NODES
graph.add_node('chat_node',chat_node)

graph.add_edge('chat_node',END)

workflow=graph.compile()

workflow