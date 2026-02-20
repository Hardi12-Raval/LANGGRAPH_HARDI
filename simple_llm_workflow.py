from langgraph.graph import StateGraph, START, END
from langchain_ollama import ChatOllama
from typing import TypedDict
from dotenv import load_dotenv

load_dotenv()

model = ChatOllama(model="phi3:mini")

class LLMState(TypedDict):
    question: str
    answer: str

def llm_qa(state: LLMState) -> LLMState:
    question = state["question"]
    prompt = f"Answer the following question: {question}"

    # ChatOllama returns AIMessage(content="...")
    answer = model.invoke(prompt).content
    
    state["answer"] = answer
    return state

graph = StateGraph(LLMState)
graph.add_node("llm_qa", llm_qa)
graph.add_edge(START, "llm_qa")
graph.add_edge("llm_qa", END)

workflow = graph.compile()

initial_state = {"question": "How far is the moon from Earth?"}
final_state = workflow.invoke(initial_state)

print(final_state)
