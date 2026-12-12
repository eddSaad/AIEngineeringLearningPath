from langgraph.graph import StateGraph, START, END
from typing import List, TypedDict
from IPython.display import Image, display

class AgentState(TypedDict):
    number1: int
    number2: int
    operation1 : str
    number3: int
    number4: int
    operation2 : str
    result1: int
    result2: int

def add_node_1(state: AgentState) -> AgentState:
    """A node that adds two first numbers"""
    state["result1"] = state["number1"] + state["number2"]
    return state

def add_node_2(state: AgentState) -> AgentState:
    """A node that adds two second numbers"""
    state["result2"] = state["number3"] + state["number4"]
    return state

def subtract_node_1(state: AgentState) -> AgentState:
    """A node that subtracts two first numbers"""
    state["result1"] = state["number1"] - state["number2"]
    return state


def subtract_node_2(state: AgentState) -> AgentState:
    """A node that subtracts two second numbers"""
    state["result2"] = state["number3"] - state["number4"]
    return state

def decide_next_node_1(state: AgentState) -> AgentState:
    """A node that decides which operation to perform next based on the first operation"""
    if state["operation1"] == "+":
        return "add_1"
    elif state["operation1"] == "-":
        return "subtract_1"

def decide_next_node_2(state: AgentState) -> AgentState:
    """A node that decides which operation to perform next based on the second operation"""
    if state["operation2"] == "+":
        return "add_2"
    elif state["operation2"] == "-":
        return "subtract_2"
    

graph = StateGraph(AgentState)
graph.add_node("add_node_1", add_node_1)
graph.add_node("subtract_node_1", subtract_node_1)
graph.add_node("add_node_2", add_node_2)
graph.add_node("subtract_node_2", subtract_node_2)
graph.add_node("route1", lambda state:state)
graph.add_node("route2", lambda state:state)

graph.add_edge(START, "route1")
graph.add_edge("add_node_1", "route2")
graph.add_edge("subtract_node_1", "route2")
graph.add_edge("add_node_2", END)
graph.add_edge("subtract_node_2", END)

graph.add_conditional_edges(
    "route1",
    decide_next_node_1, 
    {
        "add_1": "add_node_1",
        "subtract_1": "subtract_node_1"
    }
)

graph.add_conditional_edges(
    "route2",
    decide_next_node_2, 
    {
        "add_2": "add_node_2",
        "subtract_2": "subtract_node_2"
    }
)

app = graph.compile()


display(Image(app.get_graph().draw_mermaid_png))

result = app.invoke({
    "number1": 10,
    "number2": 5,
    "operation1": "+",
    "number3": 20,
    "number4": 10,
    "operation2": "-"
})
print(result["result1"])  # Output: 15
print(result["result2"])  # Output: 10


