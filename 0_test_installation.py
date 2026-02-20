from langgraph.graph import StateGraph,START,END
from typing import TypedDict
from IPython.display import Image

#define state & state which we defined is dictionery
class BMIState(TypedDict): #TypeDict is special dict hwre we used to defined in key-value pair where we can define what is the datatype
    weight_kg:float
    height_m:float
    bmi:float

def calculate_bmi(state:BMIState)->BMIState: #BMI=BODY MASS INDEX , formula=weight(kg)/(height(m))^2
    weight=state['weight_kg']
    height=state['height_m']

    bmi=weight/(height**2) #bmi value is calc here

    state['bmi']=round(bmi,2)

    return state
#define your graph
graph=StateGraph(BMIState)

#add nodes to your graph
graph.add_node('calculate_bmi',calculate_bmi)

#add edges to your graph
graph.add_edge(START,'calculate_bmi')
graph.add_edge('calculate_bmi',END)

#compile the graph
workflow=graph.compile()

#execute the graph
intial_state=({'weight_kg':80,'height_m':1.73})
final_state=workflow.invoke(intial_state)

print(final_state)

img=Image(workflow.get_graph().draw_mermaid_png())
img