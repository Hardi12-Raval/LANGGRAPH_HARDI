from langgraph.graph import StateGraph, START, END
from langchain_ollama import ChatOllama
from typing import TypedDict, Annotated
from dotenv import load_dotenv
from pydantic import BaseModel, Field
import operator

load_dotenv()

model = ChatOllama(model="phi3:mini")

# Structured output schema
class EvaluationSchema(BaseModel):
    feedback: str = Field(description="Detailed feedback for the essay")
    score: int = Field(description="score out of 10", ge=0, le=10)

structured_model = model.with_structured_output(EvaluationSchema)

# -----------------------
# STATE
# -----------------------
class EssayState(TypedDict):
    essay: str
    language_feedback: str
    analysis_feedback: str
    clarity_feedback: str
    overall_feedback: str

    # allow multiple values using operator.add
    individual_scores: Annotated[list[int], operator.add]

    avg_score: float

# -----------------------
# NODES
# -----------------------
def evaluate_language(state: EssayState):
    prompt = f"Evaluate the LANGUAGE of this essay:\n{state['essay']}"
    out = structured_model.invoke(prompt)
    return {
        "language_feedback": out.feedback,
        "individual_scores": [out.score],
    }


def evaluate_analysis(state: EssayState):
    prompt = f"Evaluate the DEPTH OF ANALYSIS of this essay:\n{state['essay']}"
    out = structured_model.invoke(prompt)
    return {
        "analysis_feedback": out.feedback,
        "individual_scores": [out.score],
    }


def evaluate_thought(state: EssayState):
    prompt = f"Evaluate the CLARITY OF THOUGHT of this essay:\n{state['essay']}"
    out = structured_model.invoke(prompt)
    return {
        "clarity_feedback": out.feedback,
        "individual_scores": [out.score],
    }


def final_evaluation(state: EssayState):
    prompt = f"""
    Based on the feedbacks:

    - LANGUAGE: {state['language_feedback']}
    - ANALYSIS: {state['analysis_feedback']}
    - CLARITY: {state['clarity_feedback']}

    Write a summarized overall evaluation.
    """

    overall = model.invoke(prompt).content

    avg_score = sum(state["individual_scores"]) / len(state["individual_scores"])

    return {
        "overall_feedback": overall,
        "avg_score": avg_score,
    }

# -----------------------
# GRAPH
# -----------------------
graph = StateGraph(EssayState)

graph.add_node("evaluate_language", evaluate_language)
graph.add_node("evaluate_analysis", evaluate_analysis)
graph.add_node("evaluate_thought", evaluate_thought)
graph.add_node("final_evaluation", final_evaluation)

# parallel evaluation
graph.add_edge(START, "evaluate_language")
graph.add_edge(START, "evaluate_analysis")
graph.add_edge(START, "evaluate_thought")

# all three flow into final evaluation
graph.add_edge("evaluate_language", "final_evaluation")
graph.add_edge("evaluate_analysis", "final_evaluation")
graph.add_edge("evaluate_thought", "final_evaluation")

graph.add_edge("final_evaluation", END)

workflow = graph.compile()

# Run
initial_state = {
    "essay": """YOUR ESSAY HERE"""
}

result = workflow.invoke(initial_state)
print(result)
