from langgraph.graph import StateGraph,START,END
from typing import TypedDict

class BatsmanState(TypedDict):
    runs:int
    balls:int
    fours:int
    sixes:int

    sr:float
    bpb:float
    boundary_percent:float

def calculate_sr(state:BatsmanState): #strikerate=playing how many balls you have how much runs
    sr=(state['runs']/state['balls'])*100
    #state['sr']=sr
    return {'sr':sr}

def calculate_bpb(state:BatsmanState): #after how many balls the batsman hits the boundary ex on 10 balls he hits 4 boundaries i.e 2.5
    bpb=state['balls']/(state['fours']+state['sixes'])
    #state['bpb']=bpb
    return {'bpb':bpb}

def calculate_boundary_percent(state:BatsmanState): #how many runs he had made in that how many runs he had made for boundaries i.e 4 and 6 and divided it by totalruns
    boundary_percent=(((state['fours']*4)+(state['sixes']*6))/state['runs'])*100
    #state['boundary_percent']=boundary_percent
    return {'boundary_percent':boundary_percent}

def summary(state:BatsmanState):
    summary=f"""
Strike Rate-{state['sr']}\n
Balls per boundaries-{state['bpb']}\n
Boundary Percent-{state['boundary_percent']}\n
"""
    #state['summary']=summary
    return {'summary':summary}

graph=StateGraph(BatsmanState)

#nodes
graph.add_node('calculate_sr',calculate_sr)
graph.add_node('calculate_bpb',calculate_bpb)
graph.add_node('calculate_boundary_percent',calculate_boundary_percent)
graph.add_node('summary',summary)

#edges
graph.add_edge(START,'calculate_sr')
graph.add_edge(START,'calculate_bpb')
graph.add_edge(START,'calculate_boundary_percent')

graph.add_edge('calculate_sr','summary')
graph.add_edge('calculate_bpb','summary')
graph.add_edge('calculate_boundary_percent','summary')

graph.add_edge('summary',END)

workflow=graph.compile()

print(workflow)

intial_state={
    'runs':100,
    'balls':50,
    'fours':6,
    'sixes':4
}

final=workflow.invoke(intial_state)

print(final)